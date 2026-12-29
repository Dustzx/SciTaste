// A single connection to the paired workstation. No arbitrary URLs, shell or RPC methods.
package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"io"
	"net"
	"net/http"
	"net/http/httptrace"
	"os"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

var hostPattern = regexp.MustCompile(`^([a-zA-Z0-9_][a-zA-Z0-9_.-]{0,63}@)?[a-zA-Z0-9][a-zA-Z0-9_.-]{0,252}$`)
var allow = map[string]bool{"access": true, "list": true, "tools": true, "history": true, "send": true, "stop": true, "models": true, "status": true, "logout": true}

type Reply struct {
	Status int    `json:"status"`
	Body   string `json:"body"`
}

func failure(status int, message string) Reply {
	b, _ := json.Marshal(map[string]string{"error": message})
	return Reply{status, string(b)}
}

type link struct {
	addr string
	proc *os.Process
	done chan struct{}
}

func (l *link) alive() bool {
	if l == nil {
		return false
	}
	select {
	case <-l.done:
		return false
	default:
		return true
	}
}
func (l *link) close() {
	if l != nil && l.proc != nil && l.alive() {
		_ = l.proc.Kill()
		<-l.done
	}
}
func (l *link) request(payload []byte, token string, timeout time.Duration) Reply {
	return l.call(payload, token, timeout, nil)
}
func (l *link) call(payload []byte, token string, timeout time.Duration, trace *httptrace.ClientTrace) Reply {
	if !l.alive() {
		return failure(503, "连接已断开，请检查 SSH 和工作站服务。")
	}
	req, err := http.NewRequest("POST", "http://"+l.addr+"/api", bytes.NewReader(payload))
	if err != nil {
		return failure(400, "无法建立请求")
	}
	if trace != nil {
		req = req.WithContext(httptrace.WithClientTrace(req.Context(), trace))
	}
	req.Host = stationAddr
	req.Header.Set("Origin", "http://"+stationAddr)
	req.Header.Set("Content-Type", "application/json")
	if token != "" {
		req.Header.Set("X-Session", token)
	}
	tr := &http.Transport{DisableKeepAlives: true}
	cli := http.Client{Timeout: timeout, Transport: tr, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	res, err := cli.Do(req)
	if err != nil {
		return failure(503, "工作台连接失败，请检查隧道和服务。发送结果不确定时请核对历史。")
	}
	defer res.Body.Close()
	b, err := io.ReadAll(io.LimitReader(res.Body, 8<<20))
	if err != nil || !json.Valid(b) {
		return failure(502, "工作台响应异常，请核对历史。")
	}
	return Reply{res.StatusCode, string(b)}
}

func sshArgs(target, addr string) ([]string, bool, error) {
	parts := strings.Split(target, "|")
	if len(parts) != 3 || (parts[0] != "login" && parts[0] != "key") || !hostPattern.MatchString(parts[1]) {
		return nil, false, errors.New("请输入 用户名@主机 或 SSH 别名。")
	}
	interactive := parts[0] == "login"
	batch, strict := "yes", "yes"
	if interactive {
		batch, strict = "no", "ask"
	}
	args := []string{"-N", "-T", "-o", "BatchMode=" + batch, "-o", "StrictHostKeyChecking=" + strict,
		"-o", "ExitOnForwardFailure=yes", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=20",
		"-o", "ServerAliveCountMax=3", "-o", "ForwardAgent=no", "-o", "ControlMaster=no", "-o", "ControlPath=none",
		"-L", addr + ":" + stationAddr}
	if parts[2] != "" {
		port, err := strconv.ParseUint(parts[2], 10, 16)
		if err != nil || port == 0 {
			return nil, false, errors.New("SSH 端口应为 1 到 65535。")
		}
		args = append(args, "-p", strconv.Itoa(int(port)))
	}
	return append(args, parts[1]), interactive, nil
}

func tunnel(host string) (*link, error) {
	if host == "" {
		return &link{addr: stationAddr}, nil
	}
	listener, err := net.Listen("tcp4", "127.0.0.1:0")
	if err != nil {
		return nil, errors.New("无法分配本机连接端口")
	}
	addr := listener.Addr().String()
	listener.Close()
	args, interactive, err := sshArgs(host, addr)
	if err != nil {
		return nil, err
	}
	proc, err := startSSH(args, interactive)
	if err != nil {
		return nil, errors.New("无法启动 Windows OpenSSH 客户端。请检查可选功能，或使用已有隧道。")
	}
	l := &link{addr: addr, proc: proc, done: make(chan struct{})}
	go func() { _, _ = proc.Wait(); close(l.done) }()
	return l, nil
}

func (l *link) verify(host string) error {
	wait := 14 * time.Second
	if strings.HasPrefix(host, "login|") {
		wait = 100 * time.Second
	}
	deadline := time.Now().Add(wait)
	// Once SSH opens the local port, don't spend the login timeout waiting on a blocked forward.
	var connected atomic.Bool
	trace := &httptrace.ClientTrace{GotConn: func(httptrace.GotConnInfo) { connected.Store(true) }}
	for time.Now().Before(deadline) {
		// Only send the code after the station responds to an anonymous access check.
		result := l.call([]byte(`{"op":"access"}`), "", 1500*time.Millisecond, trace)
		var msg struct {
			Error string `json:"error"`
		}
		if result.Status == 401 && json.Unmarshal([]byte(result.Body), &msg) == nil && strings.Contains(msg.Error, "配对码") && l.alive() {
			return nil
		}
		if connected.Load() && time.Until(deadline) > 6*time.Second {
			deadline = time.Now().Add(6 * time.Second)
		}
		if host == "" {
			return errors.New("本机 18768 端口未连接到工作台，请检查已有隧道和 Linux 服务。")
		}
		select {
		case <-l.done:
			return errors.New("SSH 已退出。请检查地址、端口、主机指纹和登录权限。密钥登录失败时可改用系统登录。")
		case <-time.After(400 * time.Millisecond):
		}
	}
	if connected.Load() {
		return errors.New("SSH 已建立，但未连通工作台。请检查 Linux 工作台服务和端口转发权限。")
	}
	return errors.New("等待 SSH 登录超时，请重新连接并在系统窗口完成登录。")
}

type Client struct {
	local       *localStation
	mu          sync.Mutex
	connect     func(string) (*link, error)
	conn        *link
	verified    bool
	host, token string
}

func (c *Client) route(host string) (*link, error) {
	if c.conn != nil && c.conn.alive() && c.host == host {
		return c.conn, nil
	}
	if c.token != "" && strings.HasPrefix(host, "login|") {
		return nil, errors.New("系统 SSH 窗口已关闭。请断开后重新连接。")
	}
	c.conn.close()
	c.verified = false
	l, err := c.connect(host)
	if err != nil {
		return nil, err
	}
	if c.token != "" {
		if err = l.verify(host); err != nil {
			l.close()
			return nil, err
		}
		c.verified = true
	}
	c.conn = l
	c.host = host
	return l, nil
}

// Call is the only exported WebView method. A session cannot change destinations.
func (c *Client) Call(host, raw string) Reply {
	var q map[string]string
	if len(raw) > 2800000 || json.Unmarshal([]byte(raw), &q) != nil {
		return failure(400, "请求无效")
	}
	op := q["op"]
	if op == "environment" {
		body, _ := json.Marshal(map[string]bool{"ssh": sshAvailable()})
		return Reply{200, string(body)}
	}
	if op == "standalone" || op == "prepare" || op == "back" || op == "pair" {
		c.mu.Lock()
		defer c.mu.Unlock()
		if c.local != nil || c.token != "" {
			return failure(409, "请先断开原工作站。")
		}
		if op == "standalone" {
			if host != "" || c.conn != nil {
				return failure(409, "请先取消关联。")
			}
			station, err := openLocal()
			if err != nil {
				return failure(503, err.Error())
			}
			c.local = station
			return success(object{"token": "connected"})
		}
		if op == "back" {
			c.conn.close()
			c.conn = nil
			c.verified = false
			c.host = ""
			return Reply{200, "{}"}
		}
		if op == "prepare" {
			l, err := c.route(host)
			if err != nil {
				return failure(503, err.Error())
			}
			// Allow cancellation and application shutdown during interactive login.
			c.mu.Unlock()
			err = l.verify(host)
			c.mu.Lock()
			if c.conn != l {
				return failure(409, "已取消连接。")
			}
			if err != nil {
				l.close()
				c.conn = nil
				return failure(503, err.Error())
			}
			c.verified = true
			return Reply{200, "{}"}
		}
		if !c.verified || !c.conn.alive() || host != c.host {
			return failure(409, "连接已失效，请返回上一步重新连接。")
		}
		result := c.conn.request([]byte(raw), "", 15*time.Second)
		if result.Status != 200 {
			return result
		}
		var pair struct {
			Token string `json:"token"`
		}
		if json.Unmarshal([]byte(result.Body), &pair) != nil || pair.Token == "" {
			return failure(502, "未收到配对回执。")
		}
		c.token = pair.Token
		return Reply{200, `{"token":"connected"}`}
	}
	if !allow[op] {
		return failure(400, "未知操作")
	}
	c.mu.Lock()
	if c.local != nil {
		defer c.mu.Unlock()
		if op == "logout" {
			c.local.close()
			c.local = nil
			return success(object{})
		}
		return c.local.call(q)
	}
	if c.token == "" {
		c.mu.Unlock()
		return failure(401, "请重新配对。")
	}
	l, err := c.route(c.host)
	token := c.token
	c.mu.Unlock()
	if err != nil {
		if op == "logout" {
			c.reset(token)
		}
		return failure(503, err.Error())
	}
	result := l.request([]byte(raw), token, 65*time.Second)
	if op == "logout" || result.Status == 401 {
		c.reset(token)
	}
	return result
}
func (c *Client) reset(token string) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if token != c.token {
		return
	}
	c.conn.close()
	c.conn = nil
	c.token = ""
	c.host = ""
}
func (c *Client) shutdown() {
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.local != nil {
		c.local.close()
		c.local = nil
	}
	if c.token != "" && c.conn.alive() {
		c.conn.request([]byte(`{"op":"logout"}`), c.token, 2*time.Second)
	}
	c.conn.close()
	c.conn = nil
	c.token = ""
}
