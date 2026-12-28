//go:build !windows && fixture

// Disposable stdio transport to run the embedded Windows UI against a test station.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"strconv"
)

var stationAddr = "127.0.0.1:18768"

func sshAvailable() bool { return os.Getenv("FIXTURE_NO_SSH") == "" }

var startSSH = func([]string, bool) (*os.Process, error) { panic("fixture never launches ssh") }

func localCommand(directory string) (*exec.Cmd, error) {
	if os.Getenv("SCITASTE_TEST_LOCAL") != "isolated" {
		return nil, fmt.Errorf("test profile required")
	}
	cmd := exec.Command("codex", "app-server", "--listen", "stdio://")
	cmd.Dir = directory
	return cmd, nil
}

func main() {
	port, err := strconv.ParseUint(os.Args[1], 10, 16)
	if err != nil || port < 1024 {
		os.Exit(2)
	}
	stationAddr = fmt.Sprintf("127.0.0.1:%d", port)
	c := Client{connect: func(host string) (*link, error) {
		if host != "login|demo-host|2222" && host != "key|demo-host|" && host != "" {
			return nil, fmt.Errorf("unknown host")
		}
		return &link{addr: fmt.Sprintf("127.0.0.1:%d", port)}, nil
	}}
	defer c.shutdown()
	in := json.NewDecoder(os.Stdin)
	out := json.NewEncoder(os.Stdout)
	for {
		var pair [2]string
		if in.Decode(&pair) != nil {
			return
		}
		if out.Encode(c.Call(pair[0], pair[1])) != nil {
			return
		}
	}
}
