package main

import (
	"context"
	"embed"
	"errors"
	"github.com/wailsapp/wails/v2"
	"github.com/wailsapp/wails/v2/pkg/options"
	"github.com/wailsapp/wails/v2/pkg/options/assetserver"
	"github.com/wailsapp/wails/v2/pkg/options/windows"
	"github.com/wailsapp/wails/v2/pkg/runtime"
	win "golang.org/x/sys/windows"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
	"unsafe"
)

//go:embed ui
var ui embed.FS

const stationAddr = "127.0.0.1:18768"

func sshPath() string {
	dir, err := win.GetSystemDirectory()
	if err != nil {
		return ""
	}
	return filepath.Join(dir, "OpenSSH", "ssh.exe")
}
func sshAvailable() bool {
	info, err := os.Stat(sshPath())
	return err == nil && info.Mode().IsRegular()
}

// Let OpenSSH own the new console and its input handles. No passwords pass through the WebView.
func startSSH(args []string, interactive bool) (*os.Process, error) {
	path := sshPath()
	if path == "" {
		return nil, os.ErrNotExist
	}
	app, err := win.UTF16PtrFromString(path)
	if err != nil {
		return nil, err
	}
	line, err := win.UTF16PtrFromString(win.ComposeCommandLine(append([]string{path}, args...)))
	if err != nil {
		return nil, err
	}
	var info win.StartupInfo
	info.Cb = uint32(unsafe.Sizeof(info))
	flags := uint32(win.CREATE_NO_WINDOW)
	if interactive {
		flags = win.CREATE_NEW_CONSOLE
	}
	var pi win.ProcessInformation
	if err = win.CreateProcess(app, line, nil, nil, false, flags, nil, nil, &info, &pi); err != nil {
		return nil, err
	}
	defer win.CloseHandle(pi.Thread)
	defer win.CloseHandle(pi.Process)
	proc, err := os.FindProcess(int(pi.ProcessId))
	if err != nil {
		win.TerminateProcess(pi.Process, 1)
	}
	return proc, err
}

func localCommand(directory string) (*exec.Cmd, error) {
	// Accept native executables only. Never execute shell wrappers or search the working directory.
	exe, err := exec.LookPath("codex.exe")
	if err != nil || !filepath.IsAbs(exe) {
		home, e := os.UserHomeDir()
		if e != nil {
			return nil, errors.New("无法读取用户目录")
		}
		matches, _ := filepath.Glob(filepath.Join(home, ".vscode", "extensions", "openai.chatgpt-*-win32-x64", "bin", "windows-x86_64", "codex.exe"))
		if len(matches) == 0 {
			return nil, errors.New("未找到本机 Codex。请安装并登录，将 codex.exe 加入 PATH 后重新启动工作台。")
		}
		exe = matches[len(matches)-1]
	}
	cmd := exec.Command(exe, "app-server", "--listen", "stdio://")
	cmd.Dir = directory
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: win.CREATE_NO_WINDOW}
	return cmd, nil
}

func main() {
	assets, _ := fs.Sub(ui, "ui")
	client := &Client{connect: tunnel}
	var ctx context.Context
	err := wails.Run(&options.App{
		Title: "SciTaste · 工作台", Width: 1160, Height: 780, MinWidth: 760, MinHeight: 560,
		BackgroundColour: options.NewRGB(247, 246, 251),
		AssetServer:      &assetserver.Options{Assets: assets},
		Windows:          &windows.Options{WebviewUserDataPath: filepath.Join(os.Getenv("LOCALAPPDATA"), "SciTaste", "WebView2")},
		OnStartup:        func(c context.Context) { ctx = c },
		OnShutdown:       func(context.Context) { client.shutdown() },
		SingleInstanceLock: &options.SingleInstanceLock{UniqueId: "9b757a66-8625-4329-913e-c5167655dd81",
			OnSecondInstanceLaunch: func(options.SecondInstanceData) {
				if ctx != nil {
					runtime.WindowUnminimise(ctx)
					runtime.WindowShow(ctx)
				}
			}},
		Bind: []interface{}{client},
	})
	if err != nil {
		os.Exit(1)
	}
}
