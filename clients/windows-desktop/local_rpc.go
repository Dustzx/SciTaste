package main

import (
	"bufio"
	"encoding/json"
	"errors"
	"io"
	"os/exec"
	"sync"
	"time"
)

// The WebView cannot select a program, a directory, an RPC method or a sandbox policy.
type object = map[string]any
type packet struct {
	ID     json.RawMessage
	Method string
	Params json.RawMessage
	Result json.RawMessage
	Error  json.RawMessage
}
type rpc struct {
	input    io.Closer
	cmd      *exec.Cmd
	enc      *json.Encoder
	messages chan packet
	closed   chan struct{}
	once     sync.Once
	seq      int
}

var disconnected = errors.New("本机工具连接中断，请核对历史后重新打开工作台。")

func (r *rpc) close() {
	r.once.Do(func() { close(r.closed); _ = r.cmd.Process.Kill() })
}

// Let the app server flush the final turn and release the thread before a
// subsequent local message starts. The reader closes messages after cmd.Wait.
func (r *rpc) finish() {
	_ = r.input.Close()
	timer := time.NewTimer(3 * time.Second)
	defer timer.Stop()
	for {
		select {
		case _, ok := <-r.messages:
			if !ok {
				return
			}
		case <-timer.C:
			r.close()
			return
		}
	}
}

func startRPC(directory string) (*rpc, error) {
	cmd, err := localCommand(directory)
	if err != nil {
		return nil, err
	}
	stdin, err := cmd.StdinPipe()
	if err != nil {
		return nil, disconnected
	}
	stdout, err := cmd.StdoutPipe()
	if err != nil {
		return nil, disconnected
	}
	if err = cmd.Start(); err != nil {
		return nil, errors.New("无法启动本机 Codex，请检查安装与登录。")
	}
	r := &rpc{input: stdin, cmd: cmd, enc: json.NewEncoder(stdin), messages: make(chan packet, 32), closed: make(chan struct{})}
	go func() {
		defer close(r.messages)
		defer cmd.Wait()
		defer r.close()
		lines := bufio.NewScanner(stdout)
		lines.Buffer(make([]byte, 8192), 32<<20)
		for lines.Scan() {
			var msg packet
			if json.Unmarshal(lines.Bytes(), &msg) != nil {
				continue
			}
			select {
			case r.messages <- msg:
			case <-r.closed:
				return
			}
		}
	}()
	err = r.call("initialize", object{"clientInfo": object{"name": "scitaste_desktop", "version": "0.3.4"}, "capabilities": object{"experimentalApi": true}}, nil)
	if err != nil || r.enc.Encode(object{"method": "initialized", "params": object{}}) != nil {
		r.close()
		return nil, errors.New("本机 Codex 初始化失败，请更新并确认已登录。")
	}
	return r, nil
}

func (r *rpc) send(method string, params object) (int, error) {
	r.seq++
	if r.enc.Encode(object{"id": r.seq, "method": method, "params": params}) != nil {
		return 0, disconnected
	}
	return r.seq, nil
}

func (r *rpc) reject(msg packet) {
	// No interactive permissions or local tool calls from this release.
	_ = r.enc.Encode(object{"id": msg.ID, "error": object{"code": -32601, "message": "Unsupported request"}})
}

func (r *rpc) call(method string, params object, out any) error {
	id, err := r.send(method, params)
	if err != nil {
		return err
	}
	timer := time.NewTimer(30 * time.Second)
	defer timer.Stop()
	for {
		select {
		case <-timer.C:
			r.close()
			return disconnected
		case msg, ok := <-r.messages:
			if !ok {
				return disconnected
			}
			if msg.Method != "" {
				if msg.ID != nil {
					r.reject(msg)
				}
				continue
			}
			var received int
			if json.Unmarshal(msg.ID, &received) != nil || received != id {
				continue
			}
			if msg.Error != nil || (out != nil && json.Unmarshal(msg.Result, out) != nil) {
				return errors.New("本机工具未完成请求，请检查版本、登录和原会话后刷新。")
			}
			return nil
		}
	}
}
