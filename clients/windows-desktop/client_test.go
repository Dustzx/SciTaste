//go:build !windows && fixture

package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"os/exec"
	"strings"
	"testing"
	"time"
)

func TestPair(t *testing.T) {
	var sends, connects int
	done := make(chan struct{})
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Host != "127.0.0.1:18768" || r.URL.Path != "/api" || r.Header.Get("Origin") != "http://"+stationAddr {
			t.Error("incorrect routing")
		}
		if r.Header.Get("X-Session") == "" {
			var q map[string]string
			json.NewDecoder(r.Body).Decode(&q)
			if q["op"] == "access" || q["code"] == "wrong" {
				w.WriteHeader(401)
				fmt.Fprint(w, `{"error":"配对码无效"}`)
				return
			}
			fmt.Fprint(w, `{"token":"test-secret"}`)
			return
		}
		if r.Header.Get("X-Session") != "test-secret" {
			t.Error("wrong pairing")
		}
		sends++
		fmt.Fprint(w, `{"ok":true}`)
	}))
	defer server.Close()
	c := Client{connect: func(host string) (*link, error) {
		connects++
		if host != "original" {
			t.Fatal("switched hosts")
		}
		return &link{addr: strings.TrimPrefix(server.URL, "http://"), done: done}, nil
	}}
	if c.Call("original", `{"op":"send"}`).Status != 401 {
		t.Fatal("unpaired")
	}
	if c.Call("original", `{"op":"pair"}`).Status != 409 || c.Call("original", `{"op":"prepare"}`).Status != 200 || c.Call("other", `{"op":"pair"}`).Status != 409 {
		t.Fatal("must check same target before pairing")
	}
	if c.Call("original", `{"op":"pair","code":"wrong"}`).Status != 401 || !c.conn.alive() {
		t.Fatal("retry")
	}
	r := c.Call("original", `{"op":"pair","code":"fixture"}`)
	if r.Status != 200 || strings.Contains(r.Body, "test-secret") {
		t.Fatal("token leak")
	}
	if c.Call("other", `{"op":"back"}`).Status != 409 || c.Call("other", `{"op":"prepare"}`).Status != 409 || c.Call("other", `{"op":"pair"}`).Status != 409 || c.Call("other", `{"op":"manage"}`).Status != 400 {
		t.Fatal("access")
	}
	if c.Call("other", `{"op":"send"}`).Status != 200 || sends != 1 {
		t.Fatal("send")
	}
	close(done)
	done = make(chan struct{})
	if c.Call("other", `{"op":"status"}`).Status != 200 || connects != 2 || sends != 2 {
		t.Fatal("reconnect")
	}
	if c.Call("", `{"op":"logout"}`).Status != 200 || c.Call("", `{"op":"access"}`).Status != 401 {
		t.Fatal("logout")
	}
}
func TestTarget(t *testing.T) {
	for _, v := range []string{"-x", "test:22", "ssh://host", "bad host", "a@b@c", "a\nb"} {
		if hostPattern.MatchString(v) {
			t.Error(v)
		}
	}
	for _, v := range []string{"lab", "user@host", "user@192.0.2.5"} {
		if !hostPattern.MatchString(v) {
			t.Error(v)
		}
	}
}

func TestArgs(t *testing.T) {
	for _, v := range []string{"login|-F|", "key|lab|65536", "key|lab|0", "login|lab|-p", "login|user@host|22|x", "ssh|host|", "login|bad host|", "login|x;id|"} {
		if _, _, err := sshArgs(v, "127.0.0.1:43210"); err == nil {
			t.Fatal(v)
		}
	}
	for _, mode := range []string{"login", "key"} {
		args, interactive, err := sshArgs(mode+"|user@lab|2222", "127.0.0.1:43210")
		joined := strings.Join(args, " ")
		strict := "BatchMode=yes -o StrictHostKeyChecking=yes"
		if mode == "login" {
			strict = "BatchMode=no -o StrictHostKeyChecking=ask"
		}
		if err != nil || interactive != (mode == "login") || !strings.Contains(joined, strict) || !strings.HasSuffix(joined, "-L 127.0.0.1:43210:127.0.0.1:18768 -p 2222 user@lab") {
			t.Fatal(joined)
		}
	}
}
func TestRejectedService(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(401)
		fmt.Fprint(w, `{"error":"unknown service"}`)
	}))
	defer srv.Close()
	c := Client{connect: func(string) (*link, error) { return &link{addr: strings.TrimPrefix(srv.URL, "http://")}, nil }}
	if c.Call("", `{"op":"prepare"}`).Status != 503 || c.Call("", `{"op":"pair"}`).Status != 409 {
		t.Fatal("unverified service")
	}
}

func TestCancelLogin(t *testing.T) {
	entered := make(chan struct{})
	release := make(chan struct{})
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		close(entered)
		<-release
		w.WriteHeader(401)
		fmt.Fprint(w, `{"error":"配对码无效"}`)
	}))
	defer server.Close()
	c := Client{connect: func(string) (*link, error) { return &link{addr: strings.TrimPrefix(server.URL, "http://")}, nil }}
	result := make(chan Reply, 1)
	go func() { result <- c.Call("login|demo|", `{"op":"prepare"}`) }()
	<-entered
	r := c.Call("", `{"op":"back"}`)
	close(release)
	if r.Status != 200 || (<-result).Status != 409 || c.conn != nil || c.verified {
		t.Fatal("stale verification after cancel")
	}
}

func TestLoopbackSSH(t *testing.T) {
	port := os.Getenv("STATION_FIXTURE_PORT")
	if port == "" {
		t.Skip("run check_ssh.py for isolated OpenSSH verification")
	}
	original := startSSH
	defer func() { startSSH = original }()
	startSSH = func(args []string, interactive bool) (*os.Process, error) {
		cmd := exec.Command("ssh", append([]string{"-F", os.Getenv("STATION_FIXTURE_CONFIG")}, args...)...)
		cmd.Stderr = os.Stderr
		if err := cmd.Start(); err != nil {
			return nil, err
		}
		return cmd.Process, nil
	}
	c := Client{connect: tunnel}
	defer c.shutdown()
	host := "login|fixture@127.0.0.1|" + port
	if r := c.Call(host, `{"op":"prepare"}`); r.Status != 200 {
		t.Fatal(r)
	}
	done := c.conn.done
	if r := c.Call(host, `{"op":"pair","code":"fixture"}`); r.Status != 200 {
		t.Fatal(r)
	}
	if r := c.Call("", `{"op":"logout"}`); r.Status != 200 {
		t.Fatal(r)
	}
	select {
	case <-done:
	case <-time.After(time.Second):
		t.Fatal("ssh process still running")
	}
}
