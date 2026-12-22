#!/bin/bash
# Read-only. No relaunch, registration change or authorization prompt.
set -eu
export PATH=/usr/bin:/bin:/usr/sbin:/sbin
if [[ "$#" -ne 0 ]]; then
    echo 'Usage: bash studio/desk/status.sh' >&2
    exit 2
fi
app="$HOME/Applications/Doom 快捷操作.app"
worker="$app/Contents/MacOS/DoomActions"
session="$app/Contents/Helpers/DoomSession"
info="$app/Contents/Info.plist"
agent="studio.doomcinematic.follow"
problem() { printf '%s\n' "$1" >&2; exit 1; }

[[ -x "$worker" && -x "$session" && -f "$info" ]] || problem "未找到完整应用。请检查 $app"
codesign --verify --strict --deep "$app" || problem "应用签名校验失败。请核对来源并重新构建。"
bundle=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$info")
[[ "$bundle" == 'studio.doomcinematic.actions' ]] || problem '应用标识不符。'
build=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$info")
version=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$info")
status=$("$worker" --status)
printf 'Doom %s (%s)  %s\n' "$version" "$build" "$status"
case "$status" in
    follow=enabled\ *) ;;
    follow=needs-approval\ *) problem '正在等待系统批准。可在系统设置的登录项与后台项目中检查。' ;;
    follow=disabled\ *) problem '自动跟随已关闭。' ;;
    *) problem '未找到可用的后台登记。' ;;
esac

job=$(launchctl print "gui/$(id -u)/$agent" 2>/dev/null) || problem '已有登记，但当前登录会话尚未载入服务。'
field() {
    printf '%s\n' "$job" | awk -v key="$1" -F ' = ' '{ sub(/^[ \t]+/,"",$1); if ($1 == key) { print $2; exit } }'
}
[[ "$(field 'parent bundle identifier')" == "$bundle" ]] || problem '服务归属与安装包不一致。'
registered=$(field 'parent bundle version')
[[ -z "$registered" || "$registered" == "$build" ]] || problem '已登记的版本与本机安装的版本不一致。请按升级说明检查。'
[[ "$(field state)" == running ]] || problem "登记存在，观察进程未运行。最近退出状态为 $(field 'last exit code')。"
# A BundleProgram job has a relative argv[0]. Check the mapped file
# in the selected PID, never a substring of the process name.
mapped() {
    [[ "$1" =~ ^[0-9]+$ ]] &&
        lsof -nP -a -p "$1" -d txt -Fn "$2" 2>/dev/null | grep -Fxq "n$2"
}
mapped "$(field pid)" "$session" || problem '无法确认观察进程正在使用此安装包。'
echo '签名和观察进程均正常。'
case "$status" in
    *' client=0 actions=0') echo '客户端已退出，手势已停止。' ;;
    *' client=0 '*) problem '客户端已退出，手势尚未停止。请稍后复核。' ;;
    *' actions=0') problem '客户端正在运行，手势可能已暂停或正在启动。请稍后复核。' ;;
    *' actions=1')
        pids=$(pgrep -u "$(id -u)" -x DoomActions || true)
        mapped "$pids" "$worker" || problem '无法确认唯一手势进程的路径。请检查是否有其他副本在运行。'
        echo '手势已随客户端运行，当前只有一份。' ;;
    *) problem '手势进程数量异常。' ;;
esac
