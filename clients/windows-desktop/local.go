package main

import (
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"sync"
	"time"
)

type threadInfo struct {
	ID, Name, Preview, Cwd string
	UpdatedAt              int64
	Status                 struct{ Type string }
}
type item struct {
	Type, Text, Phase string
	Content           []struct{ Type, Text string }
}
type turnInfo struct {
	ID, Status string
	Items      []item
}
type turnPage struct {
	Data       []turnInfo
	NextCursor string
}
type localStation struct {
	reader    *rpc
	directory string
	threads   map[string]string
	job       *localJob
	used      map[string]bool
}
type modelChoice struct {
	Model   string   `json:"model"`
	Name    string   `json:"name"`
	Efforts []string `json:"efforts"`
}

func models(r *rpc) ([]modelChoice, error) {
	rows := []modelChoice{}
	params := object{"limit": 100}
	for i := 0; i < 8; i++ {
		var page struct {
			Data []struct {
				Model, DisplayName        string
				Hidden                    bool
				SupportedReasoningEfforts []struct{ ReasoningEffort string }
			}
			NextCursor string
		}
		if err := r.call("model/list", params, &page); err != nil {
			return nil, err
		}
		for _, m := range page.Data {
			if m.Hidden || m.Model == "" {
				continue
			}
			row := modelChoice{m.Model, m.DisplayName, []string{}}
			for _, e := range m.SupportedReasoningEfforts {
				row.Efforts = append(row.Efforts, e.ReasoningEffort)
			}
			rows = append(rows, row)
		}
		if page.NextCursor == "" {
			break
		}
		params["cursor"] = page.NextCursor
	}
	return rows, nil
}

func pictures(raw string) ([]string, error) {
	if raw == "" {
		return nil, nil
	}
	urls := strings.Split(raw, "|")
	invalid := errors.New("图片格式或大小不符合要求")
	if len(urls) > 6 || len(raw) > 2400000 {
		return nil, invalid
	}
	for _, u := range urls {
		data, ok := strings.CutPrefix(u, "data:image/jpeg;base64,")
		if !ok {
			return nil, invalid
		}
		b, err := base64.StdEncoding.DecodeString(data)
		if err != nil || len(b) < 5 || b[0] != 255 || b[1] != 216 || b[2] != 255 || b[len(b)-2] != 255 || b[len(b)-1] != 217 {
			return nil, invalid
		}
	}
	return urls, nil
}

type localJob struct {
	model, effort string
	photos        []string
	mu            sync.Mutex
	key           string
	signature     [32]byte
	state         object
	stop          chan struct{}
	stopped       bool
}

func success(data any) Reply {
	body, err := json.Marshal(data)
	if err != nil {
		return failure(500, "本机响应异常")
	}
	return Reply{200, string(body)}
}

func openLocal() (*localStation, error) {
	base, err := os.UserCacheDir()
	if err != nil {
		return nil, errors.New("找不到当前用户的应用目录")
	}
	directory := filepath.Join(base, "SciTaste", "Workspace")
	if err = os.MkdirAll(directory, 0700); err != nil {
		return nil, errors.New("无法创建本机工作目录")
	}
	reader, err := startRPC(directory)
	if err != nil {
		return nil, err
	}
	return &localStation{reader: reader, directory: directory, used: map[string]bool{}}, nil
}

func (s *localStation) close() {
	s.reader.close()
	if s.job != nil {
		s.job.snapshot(true)
	}
}

// Called under the client mutex. A running turn owns a separate short-lived process.
func (s *localStation) call(q map[string]string) Reply {
	op := q["op"]
	if op == "access" {
		return success(object{"pairing": object{"kind": "standalone", "scope": "chat"}})
	}
	if op == "tools" {
		return success(object{"tools": []object{{"id": "codex", "title": "Codex", "capabilities": []string{"pictures", "models"}}}})
	}
	if q["tool"] != "codex" {
		return failure(400, "未知工具")
	}
	if op == "models" {
		rows, err := models(s.reader)
		if err != nil {
			return failure(503, "无法读取模型列表")
		}
		return success(object{"models": rows})
	}
	if op == "list" {
		var page struct{ Data []threadInfo }
		err := s.reader.call("thread/list", object{"limit": 200, "archived": false, "sourceKinds": []string{"cli", "vscode", "appServer"}, "modelProviders": []string{}, "sortKey": "updated_at", "sortDirection": "desc"}, &page)
		if err != nil {
			return failure(503, err.Error())
		}
		rows := []object{}
		s.threads = map[string]string{}
		for _, t := range page.Data {
			if t.ID == "" || t.Cwd == "" {
				continue
			}
			title := strings.TrimSpace(t.Name)
			if title == "" {
				title = strings.TrimSpace(t.Preview)
			}
			if title == "" {
				title = "未命名对话"
			}
			if runes := []rune(title); len(runes) > 120 {
				title = string(runes[:120])
			}
			s.threads[t.ID] = t.Cwd
			rows = append(rows, object{"id": t.ID, "title": title, "updated": t.UpdatedAt})
		}
		return success(object{"account": "本机", "threads": rows})
	}
	tid, key := q["id"], q["request"]
	cwd, known := s.threads[tid]
	if op == "history" {
		if !known {
			return failure(409, "会话已移出最近列表，请刷新")
		}
		return s.history(tid, q["cursor"])
	}
	if len(key) < 16 || len(key) > 64 {
		return failure(400, "请求无效")
	}
	raw, _ := json.Marshal(q)
	sig := sha256.Sum256(raw)
	if j := s.job; j != nil && j.key == key {
		if op == "send" && sig != j.signature {
			return failure(409, "请求内容已变化")
		}
		return j.snapshot(op == "stop")
	}
	if op != "send" || s.used[key] {
		return failure(409, "请核对历史，未自动重发")
	}
	if q["account"] != "本机" || strings.TrimSpace(q["text"]) == "" || len([]rune(q["text"])) > 64000 {
		return failure(400, "请检查本机账号和消息")
	}
	if tid != "" && !known {
		return failure(409, "请重新选择本机会话")
	}
	if tid == "" {
		cwd = s.directory
	}
	if s.job != nil && s.job.running() {
		return failure(409, "本机仍在回复")
	}
	photos, err := pictures(q["pictures"])
	if err != nil {
		return failure(400, err.Error())
	}
	if q["model"] == "" && q["effort"] != "" {
		return failure(400, "请选择模型")
	}
	s.used[key] = true
	j := &localJob{model: q["model"], effort: q["effort"], photos: photos, key: key, signature: sig, stop: make(chan struct{}), state: object{"id": tid, "turn": "", "running": true, "answer": "", "partial": "", "error": ""}}
	s.job = j
	go j.run(s.directory, tid, cwd, q["base"], q["text"])
	return j.snapshot(false)
}

func (s *localStation) history(id, cursor string) Reply {
	var page turnPage
	params := object{"threadId": id, "sortDirection": "desc", "limit": 6, "itemsView": "full"}
	if cursor != "" {
		params["cursor"] = cursor
	}
	if err := s.reader.call("thread/turns/list", params, &page); err != nil {
		return failure(409, err.Error())
	}
	rows := [][2]string{}
	base := ""
	for i := len(page.Data) - 1; i >= 0; i-- {
		t := page.Data[i]
		base = t.ID
		for _, it := range t.Items {
			switch it.Type {
			case "userMessage":
				var texts []string
				for _, c := range it.Content {
					switch c.Type {
					case "text":
						texts = append(texts, c.Text)
					case "image", "localImage":
						texts = append(texts, "[附件]")
					}
				}
				text := strings.Join(texts, "\n")
				if text != "" && !strings.HasPrefix(text, "<environment_context>") && !strings.HasPrefix(text, "# AGENTS.md") && !strings.HasPrefix(text, "<send_user_message_question_reply>") {
					rows = append(rows, [2]string{"user", text})
				}
			case "agentMessage":
				if it.Phase != "commentary" && it.Text != "" {
					rows = append(rows, [2]string{"assistant", it.Text})
				}
			}
		}
		if t.Status == "interrupted" || t.Status == "failed" {
			rows = append(rows, [2]string{"info", "此轮未正常完成"})
		}
	}
	return success(object{"base": base, "cursor": page.NextCursor, "messages": rows})
}

func (j *localJob) running() bool {
	j.mu.Lock()
	defer j.mu.Unlock()
	return j.state["running"] == true
}
func (j *localJob) snapshot(stop bool) Reply {
	j.mu.Lock()
	defer j.mu.Unlock()
	if stop && !j.stopped {
		close(j.stop)
		j.stopped = true
	}
	return success(j.state)
}
func (j *localJob) set(key string, value any) { j.mu.Lock(); defer j.mu.Unlock(); j.state[key] = value }
func (j *localJob) run(dir, tid, cwd, base, text string) {
	defer func() { j.photos = nil }()
	defer j.set("running", false)
	if err := j.chat(dir, tid, cwd, base, text); err != nil {
		j.set("error", err.Error())
	}
}

var changed = errors.New("原会话正在运行或已有更新，请刷新后核对。")

func checkLatest(r *rpc, tid, base string) error {
	var page turnPage
	if err := r.call("thread/turns/list", object{"threadId": tid, "itemsView": "notLoaded", "sortDirection": "desc", "limit": 1}, &page); err != nil {
		return err
	}
	if len(page.Data) == 0 {
		if base != "" {
			return changed
		}
		return nil
	}
	if page.Data[0].ID != base || page.Data[0].Status == "inProgress" {
		return changed
	}
	return nil
}

func (j *localJob) chat(dir, tid, cwd, base, text string) error {
	info, err := os.Stat(cwd)
	if err != nil || !info.IsDir() {
		return errors.New("原工作目录不可用")
	}
	r, err := startRPC(dir)
	if err != nil {
		return err
	}
	defer r.finish()
	params := object{"cwd": cwd, "sandbox": "read-only", "approvalPolicy": "never"}
	var reply struct{ Thread threadInfo }
	if tid == "" {
		err = r.call("thread/start", params, &reply)
	} else {
		if err = r.call("thread/read", object{"threadId": tid, "includeTurns": false}, &reply); err != nil {
			return err
		}
		if reply.Thread.ID != tid || reply.Thread.Cwd != cwd || reply.Thread.Status.Type == "active" {
			return changed
		}
		if err = checkLatest(r, tid, base); err != nil {
			return err
		}
		params["threadId"] = tid
		params["excludeTurns"] = true
		err = r.call("thread/resume", params, &reply)
	}
	if err != nil {
		return err
	}
	if reply.Thread.ID == "" || reply.Thread.Cwd != cwd || reply.Thread.Status.Type == "active" {
		return changed
	}
	if tid != "" {
		if reply.Thread.ID != tid {
			return changed
		}
		if err = checkLatest(r, tid, base); err != nil {
			return err
		}
	}
	tid = reply.Thread.ID
	j.set("id", tid)
	select {
	case <-j.stop:
		return errors.New("已取消发送")
	default:
	}
	var started struct{ Turn turnInfo }
	inputs := []object{{"type": "text", "text": text}}
	for _, url := range j.photos {
		inputs = append(inputs, object{"type": "image", "url": url})
	}
	args := object{"threadId": tid, "input": inputs, "approvalPolicy": "never", "sandboxPolicy": object{"type": "readOnly"}}
	if j.model != "" {
		rows, err := models(r)
		if err != nil {
			return err
		}
		if !slices.ContainsFunc(rows, func(m modelChoice) bool {
			return m.Model == j.model && (j.effort == "" || slices.Contains(m.Efforts, j.effort))
		}) {
			return errors.New("所选模型或思考深度已变化")
		}
		args["model"] = j.model
		if j.effort != "" {
			args["effort"] = j.effort
		}
	}
	err = r.call("turn/start", args, &started)
	if err != nil {
		return err
	}
	turn := started.Turn.ID
	if turn == "" {
		return disconnected
	}
	j.set("turn", turn)
	var current, partial, final string
	stop := j.stop
	var timeout <-chan time.Time
	for {
		select {
		case <-stop:
			stop = nil
			timeout = time.After(15 * time.Second)
			if _, err := r.send("turn/interrupt", object{"threadId": tid, "turnId": turn}); err != nil {
				return err
			}
		case <-timeout:
			return errors.New("停止状态未确认，请核对历史")
		case msg, ok := <-r.messages:
			if !ok {
				return disconnected
			}
			if msg.Method == "" {
				continue
			}
			if msg.ID != nil {
				r.reject(msg)
				continue
			}
			var p struct {
				ThreadID, TurnID, ItemID, Delta string
				Turn                            turnInfo
				Item                            item
			}
			if json.Unmarshal(msg.Params, &p) != nil || p.ThreadID != tid || (p.TurnID != "" && p.TurnID != turn) {
				continue
			}
			switch msg.Method {
			case "item/agentMessage/delta":
				if current != p.ItemID {
					partial = ""
					current = p.ItemID
				}
				partial += p.Delta
				j.set("partial", partial)
			case "item/started":
				if p.Item.Type == "commandExecution" || p.Item.Type == "mcpToolCall" {
					j.set("progress", "正在使用工具")
				}
			case "item/completed":
				if p.Item.Type == "agentMessage" && p.Item.Phase == "commentary" {
					j.set("progress", p.Item.Text)
				}
				if p.Item.Type == "agentMessage" && p.Item.Phase != "commentary" {
					final = p.Item.Text
				}
			case "turn/completed":
				if p.Turn.ID != turn {
					continue
				}
				if p.Turn.Status == "interrupted" {
					return errors.New("已停止当前回复")
				}
				if p.Turn.Status != "completed" || final == "" {
					return errors.New("未确认回复，请检查本机登录和历史记录")
				}
				j.set("answer", final)
				return nil
			}
		}
	}
}
