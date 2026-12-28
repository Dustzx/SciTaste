const vscode = require('vscode');
const {spawn} = require('node:child_process');
const readline = require('node:readline');
const helper = require('./local.json').helper;

exports.activate = function (context) {
    const log = vscode.window.createOutputChannel('SciTaste 账号自动切换', {log:true});
    let stopped = false, timer, child;
    const enabled = () => vscode.workspace.getConfiguration('scitaste').get('autoSwitchOnQuota',true);
    const running = new Map();
    context.subscriptions.push(
        vscode.window.onDidStartTerminalShellExecution(e => running.set(e.execution,e.terminal)),
        vscode.window.onDidEndTerminalShellExecution(e => running.delete(e.execution)),
        vscode.window.onDidCloseTerminal(t => {
            for (const [e,terminal] of running) if (terminal === t) running.delete(e);
        })
    );
    const safe = () => !stopped && enabled() && !vscode.debug.activeDebugSession &&
        !vscode.workspace.textDocuments.some(d => d.isDirty) &&
        !vscode.workspace.notebookDocuments.some(d => d.isDirty) &&
        !running.size && !vscode.tasks.taskExecutions.length;
    function schedule(delay) {
        if (!stopped) timer = setTimeout(poll,delay);
    }
    function poll() {
        if (!safe()) return schedule(30000);
        child = spawn('/usr/bin/python3',['-I','-B',helper],{stdio:['pipe','pipe','ignore']});
        const proc = child;
        let result = '', postponed = false, grace;
        const timeout = setTimeout(() => proc.kill(),90000);
        proc.stdin.on('error',() => {});
        proc.on('error',() => log.warn('无法启动额度检查'));
        readline.createInterface({input:proc.stdout}).on('line',line => {
            if (line !== 'ready') { result = line; return; }
            log.info('检测到额度耗尽，已找到有额度的独立账号');
            vscode.window.showInformationMessage('Codex 额度用尽，10 秒后将切换账号并重新加载此窗口。失败的消息不会自动重发。','推迟 10 分钟').then(action => {
                if (action) postponed = true;
            });
            grace = setTimeout(() => proc.stdin.end(safe() && !postponed ? 'confirm\n' : 'cancel\n'),10000);
        });
        proc.on('close',async code => {
            clearTimeout(timeout);
            clearTimeout(grace);
            child = undefined;
            if (stopped) return;
            if (code === 0 && result === 'reload' && safe() && !postponed) {
                log.info('已切换账号，重新加载当前窗口');
                try { await vscode.commands.executeCommand('workbench.action.reloadWindow'); }
                catch { log.warn('请手动重新加载此窗口'); }
                return schedule(600000);
            }
            if (code !== 0) log.warn('未能核对账号和窗口，稍后重试');
            schedule(postponed ? 600000 : code !== 0 || result === 'unavailable' ? 180000 : 30000);
        });
    }
    log.info('已启动本机窗口检查');
    schedule(3000);
    context.subscriptions.push(log,{dispose() {
        stopped = true;
        clearTimeout(timer);
        if (child) child.kill();
    }});
};
