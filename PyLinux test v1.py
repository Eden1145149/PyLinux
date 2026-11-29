# 欢迎使用 PythonIDE！如果觉得好用，请给个好评哦～
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pylinux 一个由python实现的仿Linux OS
当前版本:test_v1_26_9_16
"""

import sys
import os
import re
import time
import copy
import random
import fnmatch
import hashlib
import calendar
import base64 as b64mod

try:
    import readline
except ImportError:
    readline = None


# ============================================================
#  颜色
# ============================================================
class C:
    R = '\033[0m'
    B = '\033[1m'
    RED = '\033[31m'
    GRN = '\033[32m'
    YEL = '\033[33m'
    BLU = '\033[34m'
    MAG = '\033[35m'
    CYN = '\033[36m'
    WHT = '\033[37m'
    BBLU = '\033[1;34m'
    BGRN = '\033[1;32m'
    BRED = '\033[1;31m'
    BCYN = '\033[1;36m'
    DIM = '\033[2m'


# ============================================================
#  虚拟文件系统节点
# ============================================================
class Node:
    def __init__(self, name, kind='dir', content='', perm=None,
                 owner='root', group='root', target=None):
        self.name = name
        self.kind = kind                  # 'dir' | 'file' | 'link'
        self.content = content            # 文件内容 / 链接目标
        self.perm = perm if perm is not None else ('755' if kind == 'dir' else '644')
        self.owner = owner
        self.group = group
        self.target = target
        self.mtime = time.time()
        self.children = {}

    def __repr__(self):
        return f"<{self.kind} {self.name}>"


def d(name, *children, perm=None, owner='root', group='root'):
    """创建目录"""
    n = Node(name, 'dir', perm=perm, owner=owner, group=group)
    for ch in children:
        n.children[ch.name] = ch
    return n


def f(name, content='', perm=None, owner='root', group='root'):
    """创建文件"""
    return Node(name, 'file', content=content, perm=perm, owner=owner, group=group)


def l(name, target, perm='777'):
    """创建符号链接"""
    return Node(name, 'link', content=target, perm=perm)


# ============================================================
#  构建初始文件系统
# ============================================================
def build_fs():
    home = 'user'

    passwd = (
        "root:x:0:0:root:/root:/bin/bash\n"
        "daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\n"
        "bin:x:2:2:bin:/bin:/usr/sbin/nologin\n"
        "sys:x:3:3:sys:/dev:/usr/sbin/nologin\n"
        "user:x:1000:1000:User:/home/user:/bin/bash\n"
    )
    group = (
        "root:x:0:\n"
        "daemon:x:1:\n"
        "bin:x:2:\n"
        "sys:x:3:\n"
        "user:x:1000:\n"
    )
    hosts = (
        "127.0.0.1\tlocalhost\n"
        "127.0.1.1\tubuntu\n"
        "::1\t\tlocalhost ip6-localhost ip6-loopback\n"
    )
    os_release = (
        'NAME="Ubuntu"\n'
        'VERSION="22.04.3 LTS (Jammy Jellyfish)"\n'
        'ID=ubuntu\n'
        'ID_LIKE=debian\n'
        'PRETTY_NAME="Ubuntu 22.04.3 LTS"\n'
        'VERSION_ID="22.04"\n'
        'HOME_URL="https://www.ubuntu.com/"\n'
        'VERSION_CODENAME=jammy\n'
    )

    main_py = (
        "#!/usr/bin/env python3\n"
        "# -*- coding: utf-8 -*-\n\n"
        "def main():\n"
        "    print('Hello, world!')\n\n"
        "if __name__ == '__main__':\n"
        "    main()\n"
    )

    readme = (
        "# Demo Project\n\n"
        "A tiny sample project created by mini_shell.\n\n"
        "## Build\n\n"
        "    make\n\n"
        "## Run\n\n"
        "    python3 main.py\n"
    )

    makefile = (
        ".PHONY: all clean\n\n"
        "all:\n\t@echo \"building demo...\"\n\t@python3 -c \"print('ok')\"\n\n"
        "clean:\n\t@rm -f *.pyc\n\t@echo \"cleaned\"\n"
    )

    bashrc = (
        "# ~/.bashrc\n"
        "export PS1='\\u@\\h:\\w\\$ '\n"
        "alias ll='ls -alF'\n"
        "alias la='ls -A'\n"
        "alias l='ls -CF'\n"
        "alias grep='grep --color=auto'\n"
    )

    syslog = "".join(
        f"{time.strftime('%b %d %H:%M:%S', time.localtime(time.time() - i * 600))} "
        f"ubuntu systemd[1]: Started Session {1000 + i} of user user.\n"
        for i in range(20, 0, -1)
    )

    root = d('',
        d('bin',
            f('ls', 'ELF binary'), f('cat', 'ELF binary'), f('grep', 'ELF binary'),
            f('bash', 'ELF binary'), f('sh', 'ELF binary'), f('cp', 'ELF binary'),
            f('mv', 'ELF binary'), f('rm', 'ELF binary'), f('echo', 'ELF binary'),
        ),
        d('boot', f('grub.cfg', 'set timeout=5\n')),
        d('dev',
            f('null', ''), f('zero', ''), f('tty', ''), f('random', ''),
            f('urandom', ''), f('sda', ''), f('sda1', ''),
        ),
        d('etc',
            f('passwd', passwd), f('group', group), f('hosts', hosts),
            f('hostname', 'ubuntu\n'), f('os-release', os_release),
            f('fstab', 'UUID=abcd-1234 / ext4 defaults 0 1\n'),
            f('resolv.conf', 'nameserver 8.8.8.8\nnameserver 1.1.1.1\n'),
            f('shadow', 'root:*:19000:0:99999:7:::\nuser:$6$xyz:19000:0:99999:7:::\n'),
            d('apt', f('sources.list', 'deb http://archive.ubuntu.com/ubuntu jammy main\n')),
            d('ssh', f('sshd_config', 'Port 22\nPermitRootLogin no\n')),
            d('nginx', f('nginx.conf', 'worker_processes auto;\n')),
        ),
        d('home',
            d(home,
                f('.bashrc', bashrc),
                f('.bash_history', 'ls -la\ncd projects\ngit status\n'),
                f('.profile', '# ~/.profile\n'),
                d('Desktop'), d('Documents'), d('Downloads'),
                d('Music'), d('Pictures'), d('Videos'),
                f('hello.txt', 'Hello, Linux!\nWelcome to the mini shell.\n'),
                f('notes.md', '# Notes\n\n- learn shell\n- write code\n- have fun\n'),
                d('projects',
                    d('demo',
                        f('main.py', main_py),
                        f('README.md', readme),
                        f('Makefile', makefile),
                        d('src', f('utils.py', 'def add(a, b):\n    return a + b\n')),
                        d('tests', f('test_utils.py', 'from src.utils import add\n')),
                    ),
                ),
                perm='755', owner=home, group=home,
            ),
        ),
        d('lib', f('libc.so.6', 'ELF shared object')),
        d('lib64'),
        d('media'), d('mnt'),
        d('opt'),
        d('proc',
            f('version', 'Linux version 5.15.0-91-generic (buildd@lcy02) '
                         '(gcc 11.4.0) #101-Ubuntu SMP\n'),
            f('cpuinfo', 'processor\t: 0\nvendor_id\t: GenuineIntel\n'
                         'model name\t: Intel(R) Core(TM) i7-8700 CPU @ 3.20GHz\n'
                         'cpu MHz\t\t: 3192.000\n'),
            f('meminfo', 'MemTotal:        8085420 kB\nMemFree:         3354620 kB\n'
                         'MemAvailable:    5242880 kB\n'),
            f('uptime', '12345.67 9876.54\n'),
        ),
        d('root', perm='700'),
        d('run'),
        d('sbin', f('init', 'ELF binary'), f('iptables', 'ELF binary')),
        d('srv'),
        d('sys'),
        d('tmp', perm='1777'),
        d('usr',
            d('bin',
                f('python3', 'ELF binary'), f('vim', 'ELF binary'),
                f('git', 'ELF binary'), f('curl', 'ELF binary'),
                f('ssh', 'ELF binary'), f('tree', 'ELF binary'),
                f('nano', 'ELF binary'), f('top', 'ELF binary'),
            ),
            d('lib'),
            d('local', d('bin')),
            d('share', d('doc')),
        ),
        d('var',
            d('log',
                f('syslog', syslog),
                f('dpkg.log', '2023-12-01 10:00:00 install base-files:amd64 12ubuntu4\n'),
                f('auth.log', ''),
            ),
            d('tmp'),
            d('www'),
        ),
        d('lost+found'),
    )
    return root


# ============================================================
#  工具函数
# ============================================================
_ESC = {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\', 'e': '\033',
        'a': '\a', 'b': '\b', 'f': '\f', 'v': '\v', '0': '\0'}


def unescape(s):
    return re.sub(r'\\(.)', lambda m: _ESC.get(m.group(1), '\\' + m.group(1)), s)


def human_size(n):
    try:
        n = float(n)
    except Exception:
        return str(n)
    for unit in ['', 'K', 'M', 'G', 'T', 'P']:
        if abs(n) < 1024.0:
            if unit == '':
                return str(int(n))
            return f"{n:.1f}{unit}"
        n /= 1024.0
    return f"{n:.1f}E"


def fake_ip(host):
    h = 0
    for ch in host:
        h = (h * 131 + ord(ch)) & 0xffffffff
    return f"{10 + h % 200}.{(h >> 8) % 256}.{(h >> 16) % 256}.{h % 254 + 1}"


# ============================================================
#  Shell 主体
# ============================================================
class Shell:
    def __init__(self):
        self.fs = build_fs()
        self.cwd = '/home/user'
        self.user = 'user'
        self.host = 'ubuntu'
        self.env = {
            'PATH': '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin',
            'HOME': '/home/user',
            'USER': 'user',
            'LOGNAME': 'user',
            'SHELL': '/bin/bash',
            'PWD': '/home/user',
            'OLDPWD': '/home/user',
            'LANG': 'en_US.UTF-8',
            'TERM': 'xterm-256color',
            'HOSTNAME': 'ubuntu',
            'EDITOR': 'vim',
            'HISTSIZE': '1000',
        }
        self.history = []
        self.aliases = {}
        self.ret = 0
        self.running = True
        self.start_time = time.time()
        self.commands = self._build_commands()

    # ---------- 命令表 ----------
    def _build_commands(self):
        return {
            'ls': self.c_ls, 'cd': self.c_cd, 'pwd': self.c_pwd,
            'cat': self.c_cat, 'echo': self.c_echo, 'printf': self.c_printf,
            'mkdir': self.c_mkdir, 'rmdir': self.c_rmdir,
            'touch': self.c_touch, 'rm': self.c_rm,
            'cp': self.c_cp, 'mv': self.c_mv, 'ln': self.c_ln,
            'clear': self.c_clear, 'exit': self.c_exit, 'logout': self.c_exit,
            'whoami': self.c_whoami, 'hostname': self.c_hostname,
            'uname': self.c_uname, 'date': self.c_date, 'cal': self.c_cal,
            'history': self.c_history, 'which': self.c_which, 'type': self.c_type,
            'env': self.c_env, 'printenv': self.c_printenv,
            'export': self.c_export, 'unset': self.c_unset,
            'alias': self.c_alias, 'unalias': self.c_unalias,
            'set': self.c_set,
            'head': self.c_head, 'tail': self.c_tail, 'wc': self.c_wc,
            'grep': self.c_grep, 'find': self.c_find, 'tree': self.c_tree,
            'stat': self.c_stat, 'file': self.c_file,
            'chmod': self.c_chmod, 'chown': self.c_chown,
            'id': self.c_id, 'groups': self.c_groups,
            'seq': self.c_seq, 'sleep': self.c_sleep,
            'true': self.c_true, 'false': self.c_false,
            'sort': self.c_sort, 'uniq': self.c_uniq, 'rev': self.c_rev,
            'tac': self.c_tac, 'nl': self.c_nl,
            'cut': self.c_cut, 'tr': self.c_tr,
            'sed': self.c_sed, 'awk': self.c_awk,
            'base64': self.c_base64, 'md5sum': self.c_md5sum,
            'sha256sum': self.c_sha256sum,
            'du': self.c_du, 'df': self.c_df, 'free': self.c_free,
            'ps': self.c_ps, 'uptime': self.c_uptime, 'who': self.c_who,
            'sudo': self.c_sudo, 'su': self.c_su,
            'man': self.c_man, 'help': self.c_help,
            'basename': self.c_basename, 'dirname': self.c_dirname,
            'realpath': self.c_realpath, 'readlink': self.c_readlink,
            'tee': self.c_tee, 'xargs': self.c_xargs,
            'source': self.c_source, '.': self.c_source,
            'expr': self.c_expr, 'bc': self.c_bc,
            'test': self.c_test, '[': self.c_test,
            'watch': self.c_watch,
            'diff': self.c_diff, 'strings': self.c_strings,
            'hexdump': self.c_hexdump, 'xxd': self.c_hexdump, 'od': self.c_hexdump,
            'kill': self.c_kill, 'killall': self.c_kill, 'pkill': self.c_kill,
            'jobs': self.c_jobs, 'bg': self.c_jobs, 'fg': self.c_jobs,
            'umask': self.c_umask, 'sleep': self.c_sleep,
        }

    # ---------- 提示符 ----------
    def prompt(self):
        p = self.cwd
        home = self.env.get('HOME', '/home/user')
        if p == home:
            p = '~'
        elif p.startswith(home + '/'):
            p = '~' + p[len(home):]
        if self.user == 'root':
            return (f"\001{C.BRED}\002{self.user}@{self.host}\001{C.R}\002:"
                    f"\001{C.BBLU}\002{p}\001{C.R}\002# ")
        return (f"\001{C.BGRN}\002{self.user}@{self.host}\001{C.R}\002:"
                f"\001{C.BBLU}\002{p}\001{C.R}\002$ ")

    # ---------- 主循环 ----------
    def run(self):
        self._setup_readline()
        while self.running:
            try:
                line = input(self.prompt())
            except EOFError:
                print('logout')
                break
            except KeyboardInterrupt:
                print('^C')
                continue
            if not line.strip():
                continue
            self.history.append(line)
            try:
                self.run_line(line)
            except Exception as e:
                sys.stderr.write(f"{C.RED}shell: internal error: {e}{C.R}\n")
                self.ret = 1

    def _setup_readline(self):
        if readline is None:
            return
        cmds = list(self.commands.keys()) + ['vim', 'nano', 'git', 'curl',
                                             'ssh', 'top', 'python3', 'apt',
                                             'systemctl', 'ping', 'ifconfig']
        def completer(text, state):
            buf = readline.get_line_buffer()
            idx = readline.get_begidx()
            if idx == 0:
                matches = [c for c in cmds if c.startswith(text)]
            else:
                matches = self._complete_path(text)
            try:
                return matches[state]
            except IndexError:
                return None
        readline.set_completer(completer)
        readline.set_completer_delims(' \t\n;|&<>')
        try:
            readline.parse_and_bind('tab: complete')
        except Exception:
            pass

    def _complete_path(self, text):
        d = os.path.dirname(text) or '.'
        base = os.path.basename(text)
        node = self.get(d)
        if node is None or node.kind != 'dir':
            return []
        res = []
        for k in sorted(node.children):
            if k.startswith(base):
                prefix = (d + '/' if d != '.' else '')
                r = prefix + k
                if node.children[k].kind == 'dir':
                    r += '/'
                res.append(r)
        return res

    # ---------- 词法分析 ----------
    @staticmethod
    def tokenize(s):
        tokens = []
        cur = ''
        i = 0
        n = len(s)
        in_q = None
        op_prefix = ''
        while i < n:
            ch = s[i]
            if in_q:
                if ch == in_q:
                    in_q = None
                elif ch == '\\' and in_q == '"' and i + 1 < n:
                    i += 1
                    cur += s[i]
                else:
                    cur += ch
                i += 1
            else:
                if ch in '"\'':
                    in_q = ch
                    i += 1
                elif ch == '\\' and i + 1 < n:
                    i += 1
                    cur += s[i]
                    i += 1
                elif ch in ' \t':
                    if cur:
                        tokens.append(cur)
                        cur = ''
                    i += 1
                elif ch in '|&;<>':
                    if cur:
                        if cur.isdigit() and ch in '<>':
                            op_prefix = cur
                            cur = ''
                        else:
                            tokens.append(cur)
                            cur = ''
                    j = i
                    while j < n and s[j] in '|&;<>':
                        j += 1
                    tokens.append(op_prefix + s[i:j])
                    op_prefix = ''
                    i = j
                else:
                    cur += ch
                    i += 1
        if cur:
            tokens.append(cur)
        return tokens

    # ---------- 变量展开 ----------
    def expand_vars(self, s):
        s = s.replace('$?', str(self.ret))
        s = s.replace('$$', str(os.getpid()))
        s = s.replace('$#', '0')
        def rep(m):
            name = m.group(1) or m.group(2)
            return self.env.get(name, '')
        return re.sub(r'\$\{(\w+)\}|\$(\w+)', rep, s)

    def expand_arg(self, a):
        a = self.expand_vars(a)
        if a.startswith('~'):
            a = self.env.get('HOME', '/home/user') + a[1:]
        return a

    # ---------- 通配符 ----------
    def glob_expand(self, pat):
        if not any(c in pat for c in '*?['):
            return [pat]
        d = os.path.dirname(pat) or '.'
        base = os.path.basename(pat)
        node = self.get(d)
        if node is None or node.kind != 'dir':
            return [pat]
        res = []
        for k in sorted(node.children):
            if k.startswith('.') and not base.startswith('.'):
                continue
            if fnmatch.fnmatchcase(k, base):
                res.append((d + '/' + k) if d != '.' else k)
        return res or [pat]

    # ---------- 路径 ----------
    def split_path(self, path):
        if not path:
            path = '.'
        path = self.expand_vars(path)
        if path.startswith('~'):
            path = self.env.get('HOME', '/home/user') + path[1:]
        if not path.startswith('/'):
            path = (self.cwd if self.cwd != '/' else '') + '/' + path
        parts = []
        for p in path.split('/'):
            if p in ('', '.'):
                continue
            if p == '..':
                if parts:
                    parts.pop()
            else:
                parts.append(p)
        return parts

    def get(self, path, _depth=0):
        if _depth > 20:
            return None
        node = self.fs
        for p in self.split_path(path):
            if node.kind != 'dir':
                return None
            nxt = node.children.get(p)
            if nxt is None:
                return None
            if nxt.kind == 'link':
                nxt = self.get(nxt.content, _depth + 1)
                if nxt is None:
                    return None
            node = nxt
        return node

    def abspath(self, path):
        return '/' + '/'.join(self.split_path(path))

    def parent_node(self, path):
        parts = self.split_path(path)
        if not parts:
            return None, None
        name = parts[-1]
        node = self.fs
        for p in parts[:-1]:
            nxt = node.children.get(p)
            if nxt is None or nxt.kind != 'dir':
                return None, None
            node = nxt
        return node, name

    def read_file(self, path):
        n = self.get(path)
        if n is None or n.kind != 'file':
            return None
        return n.content

    def write_file(self, path, content, append=False):
        n = self.get(path)
        if n is not None and n.kind == 'file':
            n.content = (n.content if append else '') + content
            n.mtime = time.time()
            return True
        parent, name = self.parent_node(path)
        if parent is None:
            return False
        parent.children[name] = Node(name, 'file', content=content,
                                     owner=self.user, group=self.user)
        return True

    # ---------- 显示辅助 ----------
    def node_size(self, node):
        if node.kind == 'dir':
            return 4096
        return len(node.content.encode('utf-8', 'ignore'))

    def perm_str(self, node):
        p = node.perm.ljust(3, '0')
        s = 'd' if node.kind == 'dir' else ('l' if node.kind == 'link' else '-')
        for i, ch in enumerate('rwxrwxrwx'):
            try:
                bit = int(p[i // 3])
            except Exception:
                bit = 0
            s += ch if (bit >> (2 - i % 3)) & 1 else '-'
        return s

    def colorize_name(self, node, name):
        if node.kind == 'dir':
            return f"{C.BBLU}{C.B}{name}{C.R}"
        if node.kind == 'link':
            return f"{C.BCYN}{name}{C.R}"
        if name.endswith(('.zip', '.tar', '.gz', '.bz2', '.xz', '.7z', '.rar')):
            return f"{C.RED}{name}{C.R}"
        if name.endswith(('.py', '.sh', '.c', '.cpp', '.h', '.js', '.rb', '.go', '.rs', '.java')):
            return f"{C.GRN}{name}{C.R}"
        if name.endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.mp3', '.mp4', '.avi')):
            return f"{C.MAG}{name}{C.R}"
        if name.startswith('.'):
            return f"{C.CYN}{name}{C.R}"
        return name

    def long_format(self, node, name):
        perm = self.perm_str(node)
        nlink = 2 if node.kind == 'dir' else 1
        size = self.node_size(node)
        mt = time.strftime('%b %d %H:%M', time.localtime(node.mtime))
        s = f"{perm} {nlink:>2} {node.owner:<8} {node.group:<8} {size:>8} {mt} "
        s += self.colorize_name(node, name)
        if node.kind == 'link':
            s += f" -> {node.content}"
        return s

    # ---------- 执行 ----------
    def run_line(self, line):
        line = line.strip()
        if not line or line.startswith('#'):
            return
        tokens = self.tokenize(line)
        if not tokens:
            return

        # 别名展开
        if tokens[0] in self.aliases:
            tokens = self.tokenize(self.aliases[tokens[0]]) + tokens[1:]

        # 前置环境变量赋值
        while tokens and re.match(r'^[A-Za-z_]\w*=', tokens[0]):
            k, _, v = tokens[0].partition('=')
            self.env[k] = self.expand_vars(v)
            tokens = tokens[1:]
        if not tokens:
            return

        groups = []
        cur = []
        sep = None
        for t in tokens:
            if t in (';', '&&', '||'):
                groups.append((sep, cur))
                cur = []
                sep = t
            else:
                cur.append(t)
        groups.append((sep, cur))

        for sep, seg in groups:
            if not seg:
                continue
            if sep == '&&' and self.ret != 0:
                continue
            if sep == '||' and self.ret == 0:
                continue
            self.run_pipeline(seg)

    def run_pipeline(self, tokens):
        segs = []
        cur = []
        for t in tokens:
            if t == '|':
                segs.append(cur)
                cur = []
            else:
                cur.append(t)
        segs.append(cur)

        stdin_data = ''
        for seg in segs:
            argv, redir = self.parse_redirect(seg)
            if not argv:
                continue

            # 展开 & 通配符
            new_argv = []
            for i, a in enumerate(argv):
                a = self.expand_arg(a)
                if i > 0 and a.startswith('-'):
                    new_argv.append(a)
                else:
                    new_argv.extend(self.glob_expand(a))
            argv = new_argv

            if redir['in']:
                data = self.read_file(redir['in'])
                if data is None:
                    sys.stderr.write(f"bash: {redir['in']}: No such file or directory\n")
                    self.ret = 1
                    return
                stdin_data = data

            try:
                out, err, rc = self.execute(argv, stdin_data)
            except Exception as e:
                out, err, rc = '', f"{argv[0]}: {e}\n", 1

            if redir['out']:
                self.write_file(redir['out'], out, redir['append'])
                out = ''
            if redir['err']:
                self.write_file(redir['err'], err, redir['err_append'])
                err = ''

            if out:
                sys.stdout.write(out)
            if err:
                sys.stderr.write(err)

            self.ret = rc
            stdin_data = out

    def parse_redirect(self, seg):
        argv = []
        redir = {'in': None, 'out': None, 'append': False,
                 'err': None, 'err_append': False}
        i = 0
        while i < len(seg):
            t = seg[i]
            if t in ('>', '>>', '<', '2>', '2>>', '&>', '&>>'):
                if i + 1 >= len(seg):
                    break
                tgt = self.expand_arg(seg[i + 1])
                if t == '<':
                    redir['in'] = tgt
                elif t in ('>', '&>'):
                    redir['out'] = tgt
                elif t in ('>>', '&>>'):
                    redir['out'] = tgt
                    redir['append'] = True
                elif t == '2>':
                    redir['err'] = tgt
                elif t == '2>>':
                    redir['err'] = tgt
                    redir['err_append'] = True
                i += 2
            else:
                argv.append(t)
                i += 1
        return argv, redir

    def execute(self, argv, stdin_data):
        if not argv:
            return '', '', 0
        name = argv[0]
        args = argv[1:]
        fn = self.commands.get(name)
        if fn is not None:
            return fn(args, stdin_data)
        deco = DECORATIVE.get(name)
        if deco is not None:
            return deco(self, args, stdin_data)
        return '', f"{name}: command not found\n", 127

    # ========================================================
    #  基础命令
    # ========================================================
    def c_pwd(self, args, stdin):
        return self.cwd + '\n', '', 0

    def c_cd(self, args, stdin):
        target = args[0] if args else self.env.get('HOME', '/home/user')
        if target == '-':
            target = self.env.get('OLDPWD', self.cwd)
        node = self.get(target)
        if node is None:
            return '', f"bash: cd: {target}: No such file or directory\n", 1
        if node.kind != 'dir':
            return '', f"bash: cd: {target}: Not a directory\n", 1
        self.env['OLDPWD'] = self.cwd
        self.cwd = self.abspath(target)
        self.env['PWD'] = self.cwd
        if args and args[0] == '-':
            return self.cwd + '\n', '', 0
        return '', '', 0

    def c_ls(self, args, stdin):
        flags = set()
        paths = []
        for a in args:
            if a.startswith('--'):
                continue
            if a.startswith('-') and len(a) > 1:
                flags.update(a[1:])
            else:
                paths.append(a)
        if not paths:
            paths = ['.']

        out = []
        rc = 0
        multi = len(paths) > 1

        for idx, p in enumerate(paths):
            node = self.get(p)
            if node is None:
                out.append(f"ls: cannot access '{p}': No such file or directory")
                rc = 2
                continue
            if multi:
                if idx > 0:
                    out.append('')
                out.append(f"{p}:")

            if node.kind != 'dir':
                if 'l' in flags:
                    out.append(self.long_format(node, os.path.basename(p.rstrip('/')) or p))
                else:
                    out.append(self.colorize_name(node, os.path.basename(p.rstrip('/')) or p))
                continue

            names = sorted(node.children.keys())
            if 'a' not in flags and 'A' not in flags:
                names = [n for n in names if not n.startswith('.')]
            elif 'A' in flags and 'a' not in flags:
                names = [n for n in names if n not in ('.', '..')]

            if 't' in flags:
                names.sort(key=lambda n: node.children[n].mtime, reverse=True)
            if 'S' in flags:
                names.sort(key=lambda n: self.node_size(node.children[n]), reverse=True)
            if 'r' in flags:
                names.reverse()

            if 'l' in flags:
                total = sum(self.node_size(node.children[n]) for n in names)
                out.append(f"total {max(1, total // 1024)}")
                for n in names:
                    out.append(self.long_format(node.children[n], n))
            elif '1' in flags:
                for n in names:
                    out.append(self.colorize_name(node.children[n], n))
            else:
                if not names:
                    continue
                maxlen = max(len(n) for n in names) + 2
                cols = max(1, 80 // max(maxlen, 1))
                rows = (len(names) + cols - 1) // cols
                for r in range(rows):
                    cells = []
                    for cc in range(cols):
                        i = cc * rows + r
                        if i < len(names):
                            n = names[i]
                            colored = self.colorize_name(node.children[n], n)
                            cells.append(colored + ' ' * (maxlen - len(n)))
                    out.append(''.join(cells).rstrip())

        return ('\n'.join(out) + '\n' if out else ''), '', rc

    def c_cat(self, args, stdin):
        files = [a for a in args if not a.startswith('-')]
        number = any('n' in a for a in args if a.startswith('-'))
        if not files:
            content = stdin
            if number:
                content = ''.join(f"{i+1:>6}\t{l}"
                                  for i, l in enumerate(content.splitlines(True)))
            return content, '', 0
        out = []
        for fn in files:
            if fn == '-':
                out.append(stdin)
                continue
            node = self.get(fn)
            if node is None:
                return ''.join(out), f"cat: {fn}: No such file or directory\n", 1
            if node.kind == 'dir':
                return ''.join(out), f"cat: {fn}: Is a directory\n", 1
            content = node.content
            if number:
                content = ''.join(f"{i+1:>6}\t{l}"
                                  for i, l in enumerate(content.splitlines(True)))
            out.append(content)
        return ''.join(out), '', 0

    def c_echo(self, args, stdin):
        newline = True
        interp = False
        while args and re.match(r'^-[neE]+$', args[0]):
            if 'n' in args[0]:
                newline = False
            if 'e' in args[0]:
                interp = True
            args = args[1:]
        s = ' '.join(args)
        if interp:
            s = unescape(s)
        return s + ('\n' if newline else ''), '', 0

    def c_printf(self, args, stdin):
        if not args:
            return '', 'printf: usage: printf format [arguments]\n', 1
        fmt = unescape(args[0])
        vals = args[1:]
        result = ''
        vi = 0
        i = 0
        while i < len(fmt):
            ch = fmt[i]
            if ch == '%' and i + 1 < len(fmt):
                spec = fmt[i + 1]
                v = vals[vi] if vi < len(vals) else ''
                if spec == 's':
                    result += v
                elif spec == 'd':
                    try:
                        result += str(int(float(v)))
                    except Exception:
                        result += '0'
                elif spec == 'f':
                    try:
                        result += f"{float(v):.6f}"
                    except Exception:
                        result += '0.000000'
                elif spec == '%':
                    result += '%'
                    i += 2
                    continue
                else:
                    result += '%' + spec
                vi += 1
                i += 2
            else:
                result += ch
                i += 1
        return result, '', 0

    def c_mkdir(self, args, stdin):
        parents = any(a.startswith('-') and 'p' in a for a in args)
        dirs = [a for a in args if not a.startswith('-')]
        if not dirs:
            return '', 'mkdir: missing operand\n', 1
        for p in dirs:
            if self.get(p) is not None:
                if parents:
                    continue
                return '', f"mkdir: cannot create directory '{p}': File exists\n", 1
            parent, name = self.parent_node(p)
            if parent is None:
                if parents:
                    parts = self.split_path(p)
                    cur = self.fs
                    ok = True
                    for part in parts:
                        nxt = cur.children.get(part)
                        if nxt is None:
                            nxt = Node(part, 'dir', owner=self.user, group=self.user)
                            cur.children[part] = nxt
                        cur = nxt
                        if cur.kind != 'dir':
                            ok = False
                            break
                    if not ok:
                        return '', f"mkdir: cannot create directory '{p}'\n", 1
                    continue
                return '', f"mkdir: cannot create directory '{p}': No such file or directory\n", 1
            parent.children[name] = Node(name, 'dir', owner=self.user, group=self.user)
        return '', '', 0

    def c_rmdir(self, args, stdin):
        dirs = [a for a in args if not a.startswith('-')]
        for p in dirs:
            node = self.get(p)
            if node is None:
                return '', f"rmdir: failed to remove '{p}': No such file or directory\n", 1
            if node.kind != 'dir':
                return '', f"rmdir: failed to remove '{p}': Not a directory\n", 1
            if node.children:
                return '', f"rmdir: failed to remove '{p}': Directory not empty\n", 1
            parent, name = self.parent_node(p)
            if parent and name in parent.children:
                del parent.children[name]
        return '', '', 0

    def c_touch(self, args, stdin):
        files = [a for a in args if not a.startswith('-')]
        if not files:
            return '', 'touch: missing file operand\n', 1
        for p in files:
            node = self.get(p)
            if node is not None:
                node.mtime = time.time()
                continue
            parent, name = self.parent_node(p)
            if parent is None:
                return '', f"touch: cannot touch '{p}': No such file or directory\n", 1
            parent.children[name] = Node(name, 'file', owner=self.user, group=self.user)
        return '', '', 0

    def c_rm(self, args, stdin):
        recursive = any(a.startswith('-') and ('r' in a or 'R' in a) for a in args)
        force = any(a.startswith('-') and 'f' in a for a in args)
        files = [a for a in args if not a.startswith('-')]
        if not files:
            return ('', '', 0) if force else ('', 'rm: missing operand\n', 1)
        rc = 0
        errs = []
        for p in files:
            node = self.get(p)
            if node is None:
                if not force:
                    errs.append(f"rm: cannot remove '{p}': No such file or directory")
                    rc = 1
                continue
            if node.kind == 'dir' and not recursive:
                errs.append(f"rm: cannot remove '{p}': Is a directory")
                rc = 1
                continue
            parent, name = self.parent_node(p)
            if parent and name in parent.children:
                del parent.children[name]
        return '', ('\n'.join(errs) + '\n') if errs else '', rc

    def c_cp(self, args, stdin):
        recursive = any(a.startswith('-') and ('r' in a or 'R' in a) for a in args)
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2:
            return '', 'cp: missing destination file operand\n', 1
        dst = files[-1]
        dstnode = self.get(dst)
        for src in files[:-1]:
            snode = self.get(src)
            if snode is None:
                return '', f"cp: cannot stat '{src}': No such file or directory\n", 1
            if snode.kind == 'dir' and not recursive:
                return '', f"cp: -r not specified; omitting directory '{src}'\n", 1
            if dstnode is not None and dstnode.kind == 'dir':
                dstnode.children[snode.name] = copy.deepcopy(snode)
            else:
                parent, name = self.parent_node(dst)
                if parent is None:
                    return '', f"cp: cannot create regular file '{dst}'\n", 1
                n = copy.deepcopy(snode)
                n.name = name
                parent.children[name] = n
        return '', '', 0

    def c_mv(self, args, stdin):
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2:
            return '', 'mv: missing destination file operand\n', 1
        dst = files[-1]
        dstnode = self.get(dst)
        for src in files[:-1]:
            snode = self.get(src)
            if snode is None:
                return '', f"mv: cannot stat '{src}': No such file or directory\n", 1
            parent, name = self.parent_node(src)
            if parent and name in parent.children:
                del parent.children[name]
            if dstnode is not None and dstnode.kind == 'dir':
                dstnode.children[snode.name] = snode
            else:
                p2, n2 = self.parent_node(dst)
                if p2 is None:
                    return '', f"mv: cannot move '{src}' to '{dst}'\n", 1
                snode.name = n2
                p2.children[n2] = snode
        return '', '', 0

    def c_ln(self, args, stdin):
        symbolic = any(a.startswith('-') and 's' in a for a in args)
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2:
            return '', 'ln: missing file operand\n', 1
        target, linkname = files[0], files[1]
        if symbolic:
            tgt = target
        else:
            tgt = self.abspath(target)
        parent, name = self.parent_node(linkname)
        if parent is None:
            return '', f"ln: failed to create link '{linkname}'\n", 1
        parent.children[name] = Node(name, 'link', content=tgt,
                                     owner=self.user, group=self.user)
        return '', '', 0

    def c_clear(self, args, stdin):
        return '\033[2J\033[H', '', 0

    def c_exit(self, args, stdin):
        self.running = False
        return '', '', 0

    def c_whoami(self, args, stdin):
        return self.user + '\n', '', 0

    def c_hostname(self, args, stdin):
        if args and args[0] in ('-I', '-i'):
            return fake_ip(self.host) + '\n', '', 0
        return self.host + '\n', '', 0

    def c_uname(self, args, stdin):
        flags = ''.join(a[1:] for a in args if a.startswith('-'))
        base = 'Linux'
        if 'a' in flags:
            return (f"Linux {self.host} 5.15.0-91-generic #101-Ubuntu SMP "
                    f"Tue Nov 14 13:30:08 UTC 2023 x86_64 x86_64 x86_64 GNU/Linux\n"), '', 0
        parts = []
        if 's' in flags or not flags:
            parts.append('Linux')
        if 'n' in flags:
            parts.append(self.host)
        if 'r' in flags:
            parts.append('5.15.0-91-generic')
        if 'v' in flags:
            parts.append('#101-Ubuntu SMP Tue Nov 14 13:30:08 UTC 2023')
        if 'm' in flags:
            parts.append('x86_64')
        if 'p' in flags:
            parts.append('x86_64')
        if 'i' in flags:
            parts.append('x86_64')
        if 'o' in flags:
            parts.append('GNU/Linux')
        return ' '.join(parts) + '\n', '', 0

    def c_date(self, args, stdin):
        t = time.localtime()
        if args and args[0].startswith('+'):
            fmt = args[0][1:]
            try:
                return time.strftime(fmt, t) + '\n', '', 0
            except Exception:
                return '', 'date: invalid format\n', 1
        s = time.strftime('%a %b %d %H:%M:%S %Z %Y', t)
        s = re.sub(r' 0(\d)', r'  \1', s)
        return s + '\n', '', 0

    def c_cal(self, args, stdin):
        t = time.localtime()
        return calendar.month(t.tm_year, t.tm_mon) + '\n', '', 0

    def c_history(self, args, stdin):
        if args and args[0] == '-c':
            self.history.clear()
            return '', '', 0
        return ''.join(f"{i+1:>5}  {h}\n" for i, h in enumerate(self.history)), '', 0

    def c_which(self, args, stdin):
        out = []
        rc = 0
        for a in args:
            if a in self.commands:
                out.append(f"/usr/bin/{a}")
            elif a in DECORATIVE:
                out.append(f"/usr/bin/{a}")
            else:
                rc = 1
        return ('\n'.join(out) + '\n') if out else '', '', rc

    def c_type(self, args, stdin):
        out = []
        rc = 0
        for a in args:
            if a in self.commands:
                out.append(f"{a} is a shell builtin")
            elif a in DECORATIVE:
                out.append(f"{a} is /usr/bin/{a}")
            else:
                out.append(f"bash: type: {a}: not found")
                rc = 1
        return '\n'.join(out) + '\n', '', rc

    def c_env(self, args, stdin):
        return ''.join(f"{k}={v}\n" for k, v in self.env.items()), '', 0

    def c_printenv(self, args, stdin):
        if args:
            return ''.join(f"{self.env[a]}\n" for a in args if a in self.env), '', 0
        return self.c_env([], stdin)

    def c_export(self, args, stdin):
        for a in args:
            if '=' in a:
                k, _, v = a.partition('=')
                self.env[k] = v
            else:
                self.env.setdefault(a, '')
        return '', '', 0

    def c_unset(self, args, stdin):
        for a in args:
            self.env.pop(a, None)
        return '', '', 0

    def c_set(self, args, stdin):
        return self.c_env([], stdin)

    def c_alias(self, args, stdin):
        if not args:
            return ''.join(f"alias {k}='{v}'\n" for k, v in self.aliases.items()), '', 0
        for a in args:
            if '=' in a:
                k, _, v = a.partition('=')
                v = v.strip().strip("'\"")
                self.aliases[k] = v
            else:
                if a in self.aliases:
                    return f"alias {a}='{self.aliases[a]}'\n", '', 0
                return '', f"bash: alias: {a}: not found\n", 1
        return '', '', 0

    def c_unalias(self, args, stdin):
        for a in args:
            self.aliases.pop(a, None)
        return '', '', 0

    # ---------- 文本处理 ----------
    def _read_input(self, files, stdin):
        if not files:
            return stdin, None
        data = ''
        for fn in files:
            if fn == '-':
                data += stdin
                continue
            node = self.get(fn)
            if node is None:
                return None, f"{fn}: No such file or directory\n"
            if node.kind == 'dir':
                return None, f"{fn}: Is a directory\n"
            data += node.content
        return data, None

    @staticmethod
    def _parse_n(args, default=10):
        n = default
        rest = []
        i = 0
        while i < len(args):
            a = args[i]
            if a == '-n' and i + 1 < len(args):
                try:
                    n = int(args[i + 1])
                except Exception:
                    pass
                i += 2
            elif re.match(r'^-\d+$', a):
                n = int(a[1:])
                i += 1
            elif a.startswith('-') and len(a) > 1:
                i += 1
            else:
                rest.append(a)
                i += 1
        return n, rest

    def c_head(self, args, stdin):
        n, files = self._parse_n(args, 10)
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"head: {err}", 1
        lines = data.splitlines(True)
        return ''.join(lines[:n]), '', 0

    def c_tail(self, args, stdin):
        if '-f' in args:
            return '', f"tail: warning: -f is not supported in this simulation\n", 0
        n, files = self._parse_n(args, 10)
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"tail: {err}", 1
        lines = data.splitlines(True)
        return ''.join(lines[-n:]), '', 0

    def c_wc(self, args, stdin):
        flags = ''.join(a[1:] for a in args if a.startswith('-'))
        files = [a for a in args if not a.startswith('-')]
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"wc: {err}", 1
        lines = data.count('\n')
        words = len(data.split())
        chars = len(data)
        if flags == 'l':
            return f"{lines}\n", '', 0
        if flags == 'w':
            return f"{words}\n", '', 0
        if flags == 'c':
            return f"{chars}\n", '', 0
        return f"{lines:>7} {words:>7} {chars:>7}\n", '', 0

    def c_grep(self, args, stdin):
        flags = set()
        pattern = None
        files = []
        for a in args:
            if pattern is None and a.startswith('-') and len(a) > 1:
                flags.update(a[1:])
            elif pattern is None:
                pattern = a
            else:
                files.append(a)
        if pattern is None:
            return '', 'usage: grep [OPTION]... PATTERN [FILE]...\n', 2
        try:
            rx = re.compile(pattern, re.IGNORECASE if 'i' in flags else 0)
        except re.error:
            rx = re.compile(re.escape(pattern))

        recursive = 'r' in flags or 'R' in flags
        out = []
        matched_any = False

        def process(name, text):
            nonlocal matched_any
            lines = text.splitlines()
            hits = []
            for idx, ln in enumerate(lines):
                ok = bool(rx.search(ln))
                if 'v' in flags:
                    ok = not ok
                if ok:
                    hits.append((idx + 1, ln))
            if hits:
                matched_any = True
                if 'l' in flags:
                    out.append(name)
                elif 'c' in flags:
                    out.append(f"{name}:{len(hits)}")
                else:
                    for ln_no, ln in hits:
                        prefix = f"{name}:" if len(files) > 1 or recursive else ''
                        if 'n' in flags:
                            prefix += f"{ln_no}:"
                        out.append(prefix + ln)
            elif 'c' in flags:
                out.append(f"{name}:0")

        if recursive:
            start = files[0] if files else '.'
            root = self.get(start)
            if root is None:
                return '', f"grep: {start}: No such file or directory\n", 2
            def walk(node, path):
                if node.kind == 'file':
                    process(path, node.content)
                elif node.kind == 'dir':
                    for k in sorted(node.children):
                        walk(node.children[k], (path.rstrip('/') + '/' + k))
            walk(root, start)
        elif files:
            for fn in files:
                node = self.get(fn)
                if node is None:
                    out.append(f"grep: {fn}: No such file or directory")
                    continue
                if node.kind == 'dir':
                    continue
                process(fn, node.content)
        else:
            process('(standard input)', stdin)

        return ('\n'.join(out) + '\n') if out else '', '', 0 if matched_any else 1

    def c_find(self, args, stdin):
        start = '.'
        name = None
        ftype = None
        maxdepth = None
        i = 0
        while i < len(args):
            a = args[i]
            if a == '-name' and i + 1 < len(args):
                name = args[i + 1]
                i += 2
            elif a == '-type' and i + 1 < len(args):
                ftype = args[i + 1]
                i += 2
            elif a == '-maxdepth' and i + 1 < len(args):
                try:
                    maxdepth = int(args[i + 1])
                except Exception:
                    pass
                i += 2
            elif a.startswith('-'):
                i += 1
            else:
                start = a
                i += 1
        root = self.get(start)
        if root is None:
            return '', f"find: '{start}': No such file or directory\n", 1
        results = []

        def walk(node, path, depth):
            if maxdepth is not None and depth > maxdepth:
                return
            ok_type = (ftype is None or
                       (ftype == 'd' and node.kind == 'dir') or
                       (ftype == 'f' and node.kind == 'file') or
                       (ftype == 'l' and node.kind == 'link'))
            ok_name = (name is None or fnmatch.fnmatchcase(node.name, name))
            if ok_type and ok_name and depth > 0:
                results.append(path)
            if node.kind == 'dir':
                for k in sorted(node.children):
                    np = (path.rstrip('/') + '/' + k) if path != '/' else '/' + k
                    walk(node.children[k], np, depth + 1)

        walk(root, start, 0)
        return ('\n'.join(results) + '\n') if results else '', '', 0

    def c_tree(self, args, stdin):
        paths = [a for a in args if not a.startswith('-')]
        path = paths[0] if paths else '.'
        root = self.get(path)
        if root is None:
            return '', f"tree: {path}: No such file or directory\n", 1
        lines = [path]
        dirs = 0
        files = 0

        def walk(node, prefix):
            nonlocal dirs, files
            names = sorted(node.children)
            for i, n in enumerate(names):
                child = node.children[n]
                last = (i == len(names) - 1)
                conn = '└── ' if last else '├── '
                lines.append(prefix + conn + self.colorize_name(child, n))
                if child.kind == 'dir':
                    dirs += 1
                    walk(child, prefix + ('    ' if last else '│   '))
                else:
                    files += 1

        if root.kind == 'dir':
            walk(root, '')
            lines.append('')
            lines.append(f"{dirs} directories, {files} files")
        else:
            lines.append(path)
            lines.append('0 directories, 1 file')
        return '\n'.join(lines) + '\n', '', 0

    def c_stat(self, args, stdin):
        files = [a for a in args if not a.startswith('-')]
        if not files:
            return '', 'stat: missing operand\n', 1
        out = []
        for p in files:
            node = self.get(p)
            if node is None:
                out.append(f"stat: cannot statx '{p}': No such file or directory")
                continue
            size = self.node_size(node)
            mt = time.strftime('%Y-%m-%d %H:%M:%S.%f', time.localtime(node.mtime))[:-3]
            out.append(f"  File: {p}")
            out.append(f"  Size: {size:<10}\tBlocks: {max(1, size // 512):<6} IO Block: 4096   "
                       f"{'directory' if node.kind == 'dir' else 'regular file'}")
            out.append(f"Device: 801h/2049d\tInode: {abs(hash(p)) % 1000000:<10}  Links: 1")
            out.append(f"Access: ({node.perm}/{self.perm_str(node)[1:]})  "
                       f"Uid: ({1000 if node.owner == 'user' else 0}/  {node.owner})   "
                       f"Gid: ({1000 if node.group == 'user' else 0}/  {node.group})")
            out.append(f"Modify: {mt} +0800")
            out.append('')
        return '\n'.join(out) + '\n', '', 0

    def c_file(self, args, stdin):
        files = [a for a in args if not a.startswith('-')]
        out = []
        for p in files:
            node = self.get(p)
            if node is None:
                out.append(f"{p}: cannot open `{p}' (No such file or directory)")
            elif node.kind == 'dir':
                out.append(f"{p}: directory")
            elif node.kind == 'link':
                out.append(f"{p}: symbolic link to {node.content}")
            else:
                c = node.content
                if c.startswith('ELF'):
                    out.append(f"{p}: ELF 64-bit LSB pie executable, x86-64, dynamically linked")
                elif c.startswith('#!'):
                    out.append(f"{p}: a {c.splitlines()[0][2:]} script, ASCII text executable")
                elif '\0' in c:
                    out.append(f"{p}: data")
                else:
                    out.append(f"{p}: ASCII text")
        return '\n'.join(out) + '\n', '', 0

    def c_chmod(self, args, stdin):
        if len(args) < 2:
            return '', 'chmod: missing operand\n', 1
        mode = args[0]
        for p in args[1:]:
            node = self.get(p)
            if node is None:
                return '', f"chmod: cannot access '{p}': No such file or directory\n", 1
            if mode.isdigit():
                node.perm = mode[-3:].rjust(3, '0')
            else:
                perm = list(node.perm)
                who = set()
                if '+' in mode or '-' in mode or '=' in mode:
                    ops = mode
                    # 简化：只处理形如 u+x / a-x / 755
                    m = re.match(r'^([ugoa]*)([+\-=])([rwx]+)$', ops)
                    if m:
                        whos = m.group(1) or 'a'
                        op = m.group(2)
                        bits = m.group(3)
                        if 'a' in whos:
                            whos = 'ugo'
                        for w in whos:
                            idx = {'u': 0, 'g': 1, 'o': 2}[w]
                            val = int(perm[idx])
                            for b in bits:
                                if b == 'r':
                                    val = (val | 4) if op != '-' else (val & ~4)
                                elif b == 'w':
                                    val = (val | 2) if op != '-' else (val & ~2)
                                elif b == 'x':
                                    val = (val | 1) if op != '-' else (val & ~1)
                            perm[idx] = str(val)
                        node.perm = ''.join(perm)
        return '', '', 0

    def c_chown(self, args, stdin):
        if len(args) < 2:
            return '', 'chown: missing operand\n', 1
        spec = args[0]
        for p in args[1:]:
            node = self.get(p)
            if node is None:
                return '', f"chown: cannot access '{p}': No such file or directory\n", 1
            if ':' in spec:
                o, _, g = spec.partition(':')
                if o:
                    node.owner = o
                if g:
                    node.group = g
            else:
                node.owner = spec
        return '', '', 0

    def c_id(self, args, stdin):
        return ("uid=1000(user) gid=1000(user) groups=1000(user),"
                "4(adm),24(cdrom),27(sudo),30(dip),46(plugdev),120(lpadmin)\n"), '', 0

    def c_groups(self, args, stdin):
        return 'user adm cdrom sudo dip plugdev lpadmin\n', '', 0

    def c_seq(self, args, stdin):
        try:
            nums = [a for a in args if not a.startswith('-')]
            if len(nums) == 1:
                start, step, end = 1, 1, int(nums[0])
            elif len(nums) == 2:
                start, step, end = int(nums[0]), 1, int(nums[1])
            else:
                start, step, end = int(nums[0]), int(nums[1]), int(nums[2])
        except Exception:
            return '', 'seq: invalid argument\n', 1
        if step == 0:
            return '', 'seq: step cannot be zero\n', 1
        out = []
        v = start
        while (step > 0 and v <= end) or (step < 0 and v >= end):
            out.append(str(v))
            v += step
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_sleep(self, args, stdin):
        try:
            t = float(args[0]) if args else 0
        except Exception:
            return '', 'sleep: invalid time interval\n', 1
        if t > 10:
            return '', f"sleep: refusing to sleep {t}s in simulation (max 10s)\n", 1
        time.sleep(t)
        return '', '', 0

    def c_true(self, args, stdin):
        return '', '', 0

    def c_false(self, args, stdin):
        return '', '', 1

    def c_sort(self, args, stdin):
        flags = set()
        files = []
        for a in args:
            if a.startswith('-') and len(a) > 1:
                flags.update(a[1:])
            else:
                files.append(a)
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"sort: {err}", 2
        lines = data.splitlines()
        if 'n' in flags:
            def key(x):
                m = re.match(r'\s*(-?\d+(?:\.\d+)?)', x)
                return float(m.group(1)) if m else 0
            lines.sort(key=key)
        else:
            lines.sort()
        if 'r' in flags:
            lines.reverse()
        if 'u' in flags:
            seen = set()
            tmp = []
            for l in lines:
                if l not in seen:
                    seen.add(l)
                    tmp.append(l)
            lines = tmp
        return '\n'.join(lines) + ('\n' if lines else ''), '', 0

    def c_uniq(self, args, stdin):
        flags = set()
        files = []
        for a in args:
            if a.startswith('-') and len(a) > 1:
                flags.update(a[1:])
            else:
                files.append(a)
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"uniq: {err}", 1
        lines = data.splitlines()
        out = []
        i = 0
        while i < len(lines):
            j = i
            while j < len(lines) and lines[j] == lines[i]:
                j += 1
            count = j - i
            if 'd' in flags and count < 2:
                i = j
                continue
            if 'u' in flags and count > 1:
                i = j
                continue
            if 'c' in flags:
                out.append(f"{count:>7} {lines[i]}")
            else:
                out.append(lines[i])
            i = j
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_rev(self, args, stdin):
        data, err = self._read_input([a for a in args if not a.startswith('-')], stdin)
        if data is None:
            return '', f"rev: {err}", 1
        return '\n'.join(l[::-1] for l in data.splitlines()) + '\n', '', 0

    def c_tac(self, args, stdin):
        data, err = self._read_input([a for a in args if not a.startswith('-')], stdin)
        if data is None:
            return '', f"tac: {err}", 1
        lines = data.splitlines()
        return '\n'.join(reversed(lines)) + ('\n' if lines else ''), '', 0

    def c_nl(self, args, stdin):
        data, err = self._read_input([a for a in args if not a.startswith('-')], stdin)
        if data is None:
            return '', f"nl: {err}", 1
        out = []
        n = 1
        for ln in data.splitlines():
            out.append(f"{n:>6}\t{ln}")
            n += 1
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_cut(self, args, stdin):
        delim = '\t'
        fields = None
        files = []
        i = 0
        while i < len(args):
            a = args[i]
            if a == '-d' and i + 1 < len(args):
                delim = args[i + 1]
                i += 2
            elif a.startswith('-d') and len(a) > 2:
                delim = a[2:]
                i += 1
            elif a == '-f' and i + 1 < len(args):
                fields = args[i + 1]
                i += 2
            elif a.startswith('-f') and len(a) > 2:
                fields = a[2:]
                i += 1
            elif a.startswith('-'):
                i += 1
            else:
                files.append(a)
                i += 1
        if fields is None:
            return '', 'cut: you must specify a list of bytes, characters, or fields\n', 1
        idxs = []
        for part in fields.split(','):
            if '-' in part:
                a, _, b = part.partition('-')
                try:
                    lo = int(a) if a else 1
                    hi = int(b) if b else 9999
                    idxs.extend(range(lo, hi + 1))
                except Exception:
                    pass
            else:
                try:
                    idxs.append(int(part))
                except Exception:
                    pass
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"cut: {err}", 1
        out = []
        for ln in data.splitlines():
            parts = ln.split(delim)
            sel = [parts[k - 1] for k in idxs if 0 < k <= len(parts)]
            out.append(delim.join(sel))
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_tr(self, args, stdin):
        if len(args) < 2:
            return '', 'tr: missing operand\n', 1
        src, dst = args[0], args[1]

        def expand(s):
            res = []
            i = 0
            while i < len(s):
                if i + 2 < len(s) and s[i + 1] == '-':
                    a, b = ord(s[i]), ord(s[i + 2])
                    if a <= b:
                        res.extend(chr(c) for c in range(a, b + 1))
                    i += 3
                else:
                    res.append(s[i])
                    i += 1
            return res

        s = expand(src)
        d = expand(dst)
        table = {}
        for i, ch in enumerate(s):
            table[ord(ch)] = d[i] if i < len(d) else (d[-1] if d else '')
        return stdin.translate(table), '', 0

    def c_sed(self, args, stdin):
        quiet = False
        script = None
        files = []
        for a in args:
            if a == '-n':
                quiet = True
            elif a.startswith('-'):
                continue
            elif script is None:
                script = a
            else:
                files.append(a)
        if script is None:
            return '', 'sed: no script specified\n', 1
        m = re.match(r'^s(.)(.*?)\1(.*?)\1([gi]*)$', script)
        if not m:
            return '', f"sed: -e expression #1, char 1: unknown command: `{script[:1]}'\n", 1
        _, old, new, flagstr = m.groups()
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"sed: {err}", 1
        out = []
        for ln in data.splitlines():
            try:
                if 'g' in flagstr:
                    r = re.sub(old, new, ln, flags=re.IGNORECASE if 'i' in flagstr else 0)
                else:
                    r = re.sub(old, new, ln, count=1,
                               flags=re.IGNORECASE if 'i' in flagstr else 0)
            except re.error:
                r = ln
            if quiet:
                if r != ln:
                    out.append(r)
            else:
                out.append(r)
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_awk(self, args, stdin):
        fs = None
        prog = None
        files = []
        i = 0
        while i < len(args):
            a = args[i]
            if a == '-F' and i + 1 < len(args):
                fs = args[i + 1]
                i += 2
            elif a.startswith('-F'):
                fs = a[2:]
                i += 1
            elif prog is None:
                prog = a
                i += 1
            else:
                files.append(a)
                i += 1
        if prog is None:
            return '', 'awk: no program given\n', 1
        m = re.search(r'\{\s*print\s+(.+?)\s*\}', prog)
        if not m:
            return '', '', 0
        expr = m.group(1)
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"awk: {err}", 1
        sep = fs if fs else None
        out = []
        for ln in data.splitlines():
            parts = ln.split(sep) if sep else ln.split()
            toks = re.findall(r'\$\d+|\$NF|"[^"]*"', expr)
            vals = []
            for t in toks:
                if t == '$NF':
                    vals.append(parts[-1] if parts else '')
                elif t.startswith('$'):
                    try:
                        k = int(t[1:])
                        vals.append(parts[k - 1] if 0 < k <= len(parts) else '')
                    except Exception:
                        vals.append('')
                else:
                    vals.append(t.strip('"'))
            out.append(' '.join(vals))
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    # ---------- 编码 / 摘要 ----------
    def c_base64(self, args, stdin):
        decode = '-d' in args or '--decode' in args
        files = [a for a in args if not a.startswith('-')]
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"base64: {err}", 1
        try:
            if decode:
                return b64mod.b64decode(data.encode()).decode('utf-8', 'replace'), '', 0
            return b64mod.b64encode(data.encode()).decode() + '\n', '', 0
        except Exception as e:
            return '', f"base64: invalid input: {e}\n", 1

    def _digest(self, args, stdin, algo):
        files = [a for a in args if not a.startswith('-')]
        out = []
        if not files:
            h = hashlib.new(algo, stdin.encode()).hexdigest()
            return f"{h}  -\n", '', 0
        for fn in files:
            node = self.get(fn)
            if node is None or node.kind != 'file':
                out.append(f"{algo}sum: {fn}: No such file or directory")
                continue
            h = hashlib.new(algo, node.content.encode()).hexdigest()
            out.append(f"{h}  {fn}")
        return '\n'.join(out) + '\n', '', 0

    def c_md5sum(self, args, stdin):
        return self._digest(args, stdin, 'md5')

    def c_sha256sum(self, args, stdin):
        return self._digest(args, stdin, 'sha256')

    # ---------- 系统信息 ----------
    def c_du(self, args, stdin):
        paths = [a for a in args if not a.startswith('-')]
        human = any('h' in a for a in args if a.startswith('-'))
        if not paths:
            paths = ['.']
        out = []

        def total(node):
            if node.kind != 'dir':
                return self.node_size(node)
            return sum(total(c) for c in node.children.values()) + 4096

        for p in paths:
            node = self.get(p)
            if node is None:
                out.append(f"du: cannot access '{p}': No such file or directory")
                continue
            size = total(node)
            out.append(f"{human_size(size) if human else size // 1024}\t{p}")
        return '\n'.join(out) + '\n', '', 0

    def c_df(self, args, stdin):
        human = any('h' in a for a in args if a.startswith('-'))
        rows = [
            ('/dev/sda1', 52428800, 18874368, 33554432, '38%', '/'),
            ('/dev/sda2', 104857600, 41943040, 62914560, '40%', '/home'),
            ('tmpfs', 4096000, 10240, 4085760, '1%', '/run'),
            ('tmpfs', 2048000, 0, 2048000, '0%', '/dev/shm'),
            ('/dev/sda15', 106576, 6184, 100392, '6%', '/boot/efi'),
        ]
        def fmt(n):
            return human_size(n * 1024) if human else str(n * 1024 // 1024)
        out = [f"{'Filesystem':<15}{'Size':>8}{'Used':>8}{'Avail':>8}{'Use%':>6} Mounted on"]
        for fs, size, used, avail, pct, mnt in rows:
            if human:
                out.append(f"{fs:<15}{human_size(size*1024):>8}{human_size(used*1024):>8}"
                           f"{human_size(avail*1024):>8}{pct:>6} {mnt}")
            else:
                out.append(f"{fs:<15}{size//1024:>8}{used//1024:>8}{avail//1024:>8}{pct:>6} {mnt}")
        return '\n'.join(out) + '\n', '', 0

    def c_free(self, args, stdin):
        human = any('h' in a for a in args if a.startswith('-'))
        total, used, free = 8085420, 2183040, 3354620
        shared, cache, avail = 125952, 2547760, 5242880
        if human:
            return (
                f"{'':<15}{'total':>9}{'used':>9}{'free':>9}{'shared':>9}"
                f"{'buff/cache':>11}{'available':>11}\n"
                f"{'Mem:':<15}{human_size(total*1024):>9}{human_size(used*1024):>9}"
                f"{human_size(free*1024):>9}{human_size(shared*1024):>9}"
                f"{human_size(cache*1024):>11}{human_size(avail*1024):>11}\n"
                f"{'Swap:':<15}{human_size(2*1024**3):>9}{'0B':>9}"
                f"{human_size(2*1024**3):>9}\n"
            ), '', 0
        return (
            f"{'':<15}{'total':>9}{'used':>9}{'free':>9}{'shared':>9}"
            f"{'buff/cache':>11}{'available':>11}\n"
            f"{'Mem:':<15}{total:>9}{used:>9}{free:>9}{shared:>9}{cache:>11}{avail:>11}\n"
            f"{'Swap:':<15}{2097148:>9}{0:>9}{2097148:>9}\n"
        ), '', 0

    def c_ps(self, args, stdin):
        out = ["USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND",
               "root         1  0.0  0.1 167776 11232 ?        Ss   09:00   0:02 /sbin/init",
               "root         2  0.0  0.0      0     0 ?        S    09:00   0:00 [kthreadd]",
               "root       412  0.0  0.2  85432 21004 ?        Ss   09:00   0:00 /usr/sbin/sshd",
               "root       520  0.0  0.3 210432 32456 ?        Ss   09:00   0:00 /usr/sbin/nginx",
               "user      1024  0.0  0.1  21432  9216 pts/0    Ss   09:01   0:00 -bash",
               "user      1588  0.1  0.4  61234 41200 pts/0    S    09:05   0:01 python3 mini_shell.py",
               "user      1602  0.0  0.0  11532  3210 pts/0    R+   09:07   0:00 ps aux"]
        return '\n'.join(out) + '\n', '', 0

    def c_uptime(self, args, stdin):
        up = int(time.time() - self.start_time) + 12345
        h, rem = divmod(up, 3600)
        m = rem // 60
        now = time.strftime('%H:%M:%S')
        return (f" {now} up {h}:{m:02d},  1 user,  load average: 0.08, 0.03, 0.01\n"), '', 0

    def c_who(self, args, stdin):
        return "user     pts/0        2023-12-01 09:01 (:0)\n", '', 0

    def c_sudo(self, args, stdin):
        while args and args[0].startswith('-'):
            if args[0] in ('-u', '-g', '-p') and len(args) > 1:
                args = args[2:]
            else:
                args = args[1:]
        if not args:
            return '', 'usage: sudo command\n', 1
        return self.execute(args, stdin)

    def c_su(self, args, stdin):
        return '', 'su: authentication failure (simulation)\n', 1

    def c_man(self, args, stdin):
        if not args:
            return "What manual page do you want?\n", '', 1
        name = args[0]
        desc = MAN_DB.get(name)
        if desc is None:
            return '', f"No manual entry for {name}\n", 1
        return desc, '', 0

    def c_help(self, args, stdin):
        out = ["mini_shell - a Python Linux shell simulation", "",
               "内置命令:"]
        names = sorted(self.commands.keys())
        line = '  '
        for n in names:
            if len(line) + len(n) + 2 > 78:
                out.append(line)
                line = '  '
            line += n + '  '
        if line.strip():
            out.append(line)
        out.append("")
        out.append("支持: 管道 |  重定向 > >> <  逻辑 && || ;  通配符 * ?  变量 $VAR  ~")
        out.append("大量外部命令以装饰形式提供(vim/git/curl/apt/systemctl/ping ...)")
        return '\n'.join(out) + '\n', '', 0

    def c_basename(self, args, stdin):
        if not args:
            return '', 'basename: missing operand\n', 1
        p = args[0].rstrip('/')
        return (p.split('/')[-1] if p else '/') + '\n', '', 0

    def c_dirname(self, args, stdin):
        if not args:
            return '', 'dirname: missing operand\n', 1
        p = args[0].rstrip('/')
        return (p.rsplit('/', 1)[0] if '/' in p else '.') + '\n', '', 0

    def c_realpath(self, args, stdin):
        return ''.join(self.abspath(a) + '\n' for a in args), '', 0

    def c_readlink(self, args, stdin):
        out = []
        for a in args:
            node = self.get(a)
            if node is not None and node.kind == 'link':
                out.append(node.content)
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_tee(self, args, stdin):
        append = '-a' in args or '--append' in args
        files = [a for a in args if not a.startswith('-')]
        for fn in files:
            self.write_file(fn, stdin, append=append)
        return stdin, '', 0

    def c_xargs(self, args, stdin):
        if not args:
            args = ['echo']
        items = stdin.split()
        if not items:
            return '', '', 0
        return self.execute(args + items, '')

    def c_source(self, args, stdin):
        if not args:
            return '', 'source: filename argument required\n', 1
        node = self.get(args[0])
        if node is None or node.kind != 'file':
            return '', f"bash: {args[0]}: No such file or directory\n", 1
        for line in node.content.splitlines():
            line = line.strip()
            if line and not line.startswith('#'):
                self.run_line(line)
        return '', '', 0

    def c_expr(self, args, stdin):
        if not args:
            return '', 'expr: missing operand\n', 2
        expr = ' '.join(args)
        expr = expr.replace('+', ' + ').replace('-', ' - ').replace('*', ' * ')
        expr = expr.replace('/', ' / ').replace('%', ' % ')
        try:
            if not re.match(r'^[\d\s\+\-\*/%()]+$', expr):
                return '', 'expr: non-integer argument\n', 2
            val = eval(expr, {'__builtins__': {}}, {})
            return str(val) + '\n', '', 0 if val != 0 else 1
        except Exception:
            return '', 'expr: syntax error\n', 2

    def c_bc(self, args, stdin):
        lines = stdin.splitlines()
        if not lines:
            return '', '', 0
        out = []
        for ln in lines:
            ln = ln.strip()
            if not ln:
                continue
            try:
                if not re.match(r'^[\d\s\.\+\-\*/%()]+$', ln):
                    out.append('(standard_in) 1: syntax error')
                    continue
                val = eval(ln, {'__builtins__': {}}, {})
                if isinstance(val, float) and val == int(val):
                    out.append(str(int(val)))
                else:
                    out.append(str(val))
            except Exception:
                out.append('(standard_in) 1: syntax error')
        return '\n'.join(out) + '\n', '', 0

    def c_test(self, args, stdin):
        if args and args[-1] == ']':
            args = args[:-1]
        if not args:
            return '', '', 1
        # 支持 -f -d -e -z -n 以及简单比较
        if len(args) == 2 and args[0] in ('-f', '-d', '-e', '-z', '-n', '-s'):
            op, val = args
            if op == '-z':
                return '', '', 0 if val == '' else 1
            if op == '-n':
                return '', '', 0 if val != '' else 1
            node = self.get(val)
            if op == '-e':
                return '', '', 0 if node else 1
            if op == '-f':
                return '', '', 0 if node and node.kind == 'file' else 1
            if op == '-d':
                return '', '', 0 if node and node.kind == 'dir' else 1
            if op == '-s':
                return '', '', 0 if node and self.node_size(node) > 0 else 1
        if len(args) == 3:
            a, op, b = args
            try:
                if op in ('-eq', '-ne', '-gt', '-lt', '-ge', '-le'):
                    x, y = int(a), int(b)
                    res = {'-eq': x == y, '-ne': x != y, '-gt': x > y,
                           '-lt': x < y, '-ge': x >= y, '-le': x <= y}[op]
                    return '', '', 0 if res else 1
            except ValueError:
                return '', f"test: {a}: integer expression expected\n", 2
            if op in ('=', '=='):
                return '', '', 0 if a == b else 1
            if op == '!=':
                return '', '', 0 if a != b else 1
        return '', '', 0 if args[0] else 1

    def c_watch(self, args, stdin):
        cmd = [a for a in args if not a.startswith('-')]
        if not cmd:
            return '', 'watch: no command specified\n', 1
        out, err, rc = self.execute(cmd, '')
        header = f"Every 2.0s: {' '.join(cmd):<50} {self.host}: {time.strftime('%a %b %d %H:%M:%S %Y')}\n\n"
        return header + out, err, rc

    def c_diff(self, args, stdin):
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2:
            return '', 'diff: missing operand\n', 2
        n1 = self.get(files[0])
        n2 = self.get(files[1])
        if n1 is None or n2 is None:
            return '', f"diff: {files[0] if n1 is None else files[1]}: No such file or directory\n", 2
        a = n1.content.splitlines()
        b = n2.content.splitlines()
        if a == b:
            return '', '', 0
        out = [f"--- {files[0]}", f"+++ {files[1]}"]
        for i in range(max(len(a), len(b))):
            la = a[i] if i < len(a) else None
            lb = b[i] if i < len(b) else None
            if la != lb:
                if la is not None:
                    out.append(f"-{la}")
                if lb is not None:
                    out.append(f"+{lb}")
        return '\n'.join(out) + '\n', '', 1

    def c_strings(self, args, stdin):
        files = [a for a in args if not a.startswith('-')]
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"strings: {err}", 1
        found = re.findall(r'[ -~]{4,}', data)
        return '\n'.join(found) + ('\n' if found else ''), '', 0

    def c_hexdump(self, args, stdin):
        files = [a for a in args if not a.startswith('-')]
        data, err = self._read_input(files, stdin)
        if data is None:
            return '', f"hexdump: {err}", 1
        raw = data.encode()
        out = []
        for i in range(0, len(raw), 16):
            chunk = raw[i:i + 16]
            hexpart = ' '.join(f"{b:02x}" for b in chunk)
            hexpart = hexpart[:23] + ' ' + hexpart[23:] if len(hexpart) > 23 else hexpart
            ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            out.append(f"{i:08x}  {hexpart:<48}  |{ascii_part}|")
        out.append(f"{len(raw):08x}")
        return '\n'.join(out) + '\n', '', 0

    def c_kill(self, args, stdin):
        pids = [a for a in args if not a.startswith('-')]
        if not pids:
            return '', 'kill: usage: kill [-s sigspec | -n signum | -sigspec] pid\n', 1
        return '', f"bash: kill: ({pids[0]}) - Operation not permitted\n", 1

    def c_jobs(self, args, stdin):
        return '', '', 0

    def c_umask(self, args, stdin):
        if args:
            return '', '', 0
        return '0022\n', '', 0


# ============================================================
#  装饰性命令(输出逼真，但不改变系统)
# ============================================================
def _deco_top(sh, args, stdin):
    up = int(time.time() - sh.start_time) + 12345
    h, rem = divmod(up, 3600)
    m = rem // 60
    return (
        f"top - {time.strftime('%H:%M:%S')} up {h}:{m:02d},  1 user,  load average: 0.08, 0.03, 0.01\n"
        "Tasks: 128 total,   1 running, 127 sleeping,   0 stopped,   0 zombie\n"
        "%Cpu(s):  1.3 us,  0.7 sy,  0.0 ni, 97.8 id,  0.2 wa,  0.0 hi,  0.0 si,  0.0 st\n"
        "MiB Mem :   7895.0 total,   3276.0 free,   2131.9 used,   2487.1 buff/cache\n"
        "MiB Swap:   2048.0 total,   2048.0 free,      0.0 used.   5120.4 avail Mem\n\n"
        "    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND\n"
        "      1 root      20   0  167776  11232   8408 S   0.0   0.1   0:02.11 systemd\n"
        "    412 root      20   0   85432  21004   9024 S   0.0   0.3   0:00.45 sshd\n"
        "    520 root      20   0  210432  32456  12032 S   0.0   0.4   0:00.21 nginx\n"
        "   1024 user      20   0   21432   9216   7104 S   0.0   0.1   0:00.03 bash\n"
        "   1588 user      20   0   61234  41200  10240 S   0.1   0.5   0:01.02 python3\n"
    ), '', 0


def _deco_ping(sh, args, stdin):
    host = [a for a in args if not a.startswith('-')]
    host = host[0] if host else 'localhost'
    ip = fake_ip(host)
    lines = [f"PING {host} ({ip}) 56(84) bytes of data."]
    total = 0.0
    for i in range(4):
        t = round(random.uniform(5, 40), 3)
        total += t
        lines.append(f"64 bytes from {ip}: icmp_seq={i+1} ttl=64 time={t} ms")
    lines.append("")
    lines.append(f"--- {host} ping statistics ---")
    lines.append("4 packets transmitted, 4 received, 0% packet loss, time 3004ms")
    lines.append(f"rtt min/avg/max/mdev = {total/4:.3f}/{total/4:.3f}/{total/4:.3f}/0.000 ms")
    return '\n'.join(lines) + '\n', '', 0


def _deco_ifconfig(sh, args, stdin):
    return (
        "eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500\n"
        "        inet 192.168.1.100  netmask 255.255.255.0  broadcast 192.168.1.255\n"
        "        inet6 fe80::20c:29ff:fe12:3456  prefixlen 64  scopeid 0x20<link>\n"
        "        ether 00:0c:29:12:34:56  txqueuelen 1000  (Ethernet)\n"
        "        RX packets 12543  bytes 15234567 (15.2 MB)\n"
        "        RX errors 0  dropped 0  overruns 0  frame 0\n"
        "        TX packets 8932  bytes 8932100 (8.9 MB)\n"
        "        TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0\n\n"
        "lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536\n"
        "        inet 127.0.0.1  netmask 255.0.0.0\n"
        "        inet6 ::1  prefixlen 128  scopeid 0x10<host>\n"
        "        loop  txqueuelen 1000  (Local Loopback)\n"
    ), '', 0


def _deco_netstat(sh, args, stdin):
    return (
        "Active Internet connections (only servers)\n"
        "Proto Recv-Q Send-Q Local Address           Foreign Address         State\n"
        "tcp        0      0 0.0.0.0:22              0.0.0.0:*               LISTEN\n"
        "tcp        0      0 0.0.0.0:80              0.0.0.0:*               LISTEN\n"
        "tcp        0      0 127.0.0.53:53           0.0.0.0:*               LISTEN\n"
        "tcp6       0      0 :::22                   :::*                    LISTEN\n"
    ), '', 0


def _deco_ss(sh, args, stdin):
    return _deco_netstat(sh, args, stdin)


def _deco_curl(sh, args, stdin):
    urls = [a for a in args if not a.startswith('-')]
    if not urls:
        return '', 'curl: try \'curl --help\' for more information\n', 2
    url = urls[0]
    if 'http' not in url:
        return '', f"curl: (3) URL using bad/illegal format or missing URL\n", 3
    return (
        "<!DOCTYPE html>\n"
        "<html>\n<head><title>Example Domain</title></head>\n"
        "<body>\n<h1>Example Domain</h1>\n"
        "<p>This domain is for use in illustrative examples.</p>\n"
        "</body>\n</html>\n"
    ), '', 0


def _deco_wget(sh, args, stdin):
    urls = [a for a in args if not a.startswith('-')]
    url = urls[0] if urls else 'http://example.com'
    name = url.rstrip('/').split('/')[-1] or 'index.html'
    return (
        f"--{time.strftime('%Y-%m-%d %H:%M:%S')}--  {url}\n"
        f"Resolving example.com (example.com)... {fake_ip('example.com')}\n"
        f"Connecting to example.com (example.com)|{fake_ip('example.com')}|:80... connected.\n"
        "HTTP request sent, awaiting response... 200 OK\n"
        "Length: 1256 (1.2K) [text/html]\n"
        f"Saving to: '{name}'\n\n"
        f"{name:<30} 100%[=====================================>]   1.23K  --.-KB/s    in 0s\n\n"
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} (12.3 MB/s) - '{name}' saved [1256/1256]\n"
    ), '', 0


def _deco_ssh(sh, args, stdin):
    host = [a for a in args if not a.startswith('-')]
    host = host[0] if host else 'localhost'
    if '@' in host:
        user, _, h = host.partition('@')
    else:
        user, h = sh.user, host
    return '', f"ssh: connect to host {h} port 22: Connection timed out\n", 255


def _deco_scp(sh, args, stdin):
    return '', "ssh: connect to host: Connection timed out\nlost connection\n", 1


def _deco_rsync(sh, args, stdin):
    return (
        "sending incremental file list\n"
        "\n"
        "sent 76 bytes  received 12 bytes  176.00 bytes/sec\n"
        "total size is 0  speedup is 0.00\n"
    ), '', 0


def _deco_apt(sh, args, stdin):
    if not args:
        return ("apt 2.4.10 (amd64)\nUsage: apt [options] command\n\n"
                "Commands:\n  list - list packages\n  search - search in package descriptions\n"
                "  show - show package details\n  install - install packages\n"
                "  remove - remove packages\n  update - update list of available packages\n"
                "  upgrade - upgrade the system\n"), '', 0
    sub = args[0]
    if sub == 'update':
        return (
            "Hit:1 http://archive.ubuntu.com/ubuntu jammy InRelease\n"
            "Hit:2 http://security.ubuntu.com/ubuntu jammy-security InRelease\n"
            "Reading package lists... Done\n"
            "Building dependency tree... Done\n"
            "Reading state information... Done\n"
            "All packages are up to date.\n"
        ), '', 0
    if sub == 'upgrade':
        return (
            "Reading package lists... Done\n"
            "Building dependency tree... Done\n"
            "Reading state information... Done\n"
            "Calculating upgrade... Done\n"
            "0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.\n"
        ), '', 0
    if sub == 'install':
        pkgs = [a for a in args[1:] if not a.startswith('-')]
        if not pkgs:
            return '', 'E: Invalid operation install\n', 100
        pkg = pkgs[0]
        return (
            "Reading package lists... Done\n"
            "Building dependency tree... Done\n"
            "Reading state information... Done\n"
            f"The following NEW packages will be installed:\n  {pkg}\n"
            "0 upgraded, 1 newly installed, 0 to remove and 0 not upgraded.\n"
            f"Need to get 1,234 kB of archives.\n"
            f"After this operation, 4,567 kB of additional disk space will be used.\n"
            f"Get:1 http://archive.ubuntu.com/ubuntu jammy/main amd64 {pkg} amd64 1.0-1 [1,234 kB]\n"
            "Fetched 1,234 kB in 0s (5,678 kB/s)\n"
            f"Selecting previously unselected package {pkg}.\n"
            f"Unpacking {pkg} (1.0-1) ...\n"
            f"Setting up {pkg} (1.0-1) ...\n"
            "Processing triggers for man-db (2.10.2-1) ...\n"
        ), '', 0
    if sub in ('list', 'search', 'show'):
        return (
            "Listing...\n"
            "bash/jammy,now 5.1-6ubuntu1 amd64 [installed]\n"
            "coreutils/jammy,now 8.32-4.1ubuntu1 amd64 [installed]\n"
            "python3/jammy,now 3.10.6-1~22.04 amd64 [installed]\n"
        ), '', 0
    return '', f"E: Invalid operation {sub}\n", 100


def _deco_systemctl(sh, args, stdin):
    sub = args[0] if args else 'status'
    if sub == 'status':
        return (
            "● ubuntu\n"
            "    State: running\n"
            "     Jobs: 0 queued\n"
            "   Failed: 0 units\n"
            "    Since: Thu 2023-12-01 09:00:00 CST; 2h 5min ago\n"
            "   CGroup: /system.slice\n"
            "           ├─1 /sbin/init splash\n"
            "           ├─412 /usr/sbin/sshd -D\n"
            "           └─520 nginx: master process /usr/sbin/nginx\n"
        ), '', 0
    if sub == 'list-units':
        return (
            "  UNIT                     LOAD   ACTIVE SUB     DESCRIPTION\n"
            "  cron.service             loaded active running Regular background program processing daemon\n"
            "  nginx.service            loaded active running A high performance web server\n"
            "  ssh.service              loaded active running OpenBSD Secure Shell server\n"
            "  systemd-journald.service loaded active running Journal Service\n"
            "  systemd-logind.service   loaded active running User Login Management\n"
        ), '', 0
    return '', '', 0


def _deco_git(sh, args, stdin):
    if not args:
        return (
            "usage: git [--version] [--help] <command> [<args>]\n\n"
            "These are common Git commands:\n\n"
            "   clone     Clone a repository\n"
            "   init      Create an empty Git repository\n"
            "   add       Add file contents to the index\n"
            "   commit    Record changes to the repository\n"
            "   status    Show the working tree status\n"
            "   log       Show commit logs\n"
            "   push      Update remote refs\n"
        ), '', 0
    sub = args[0]
    if sub == 'status':
        return (
            "On branch main\n"
            "Your branch is up to date with 'origin/main'.\n\n"
            "Changes not staged for commit:\n"
            "  (use \"git add <file>...\" to update what will be committed)\n"
            "  (use \"git restore <file>...\" to discard changes in working directory)\n"
            "\tmodified:   main.py\n\n"
            "no changes added to commit (use \"git add\" and/or \"git commit -a\")\n"
        ), '', 0
    if sub == 'log':
        return (
            "commit 8f2a1c9d4e5b6a7c8d9e0f1a2b3c4d5e6f7a8b9c (HEAD -> main, origin/main)\n"
            "Author: User <user@ubuntu>\n"
            "Date:   Fri Dec 1 10:23:45 2023 +0800\n\n"
            "    initial commit\n"
        ), '', 0
    if sub == 'init':
        return "Initialized empty Git repository in /home/user/projects/demo/.git/\n", '', 0
    if sub == 'branch':
        return "* main\n  dev\n", '', 0
    return '', '', 0


def _deco_vim(sh, args, stdin):
    files = [a for a in args if not a.startswith('-')]
    name = files[0] if files else ''
    content = ''
    node = sh.get(name) if name else None
    if node is not None and node.kind == 'file':
        content = node.content
    lines = content.splitlines()[:20] if content else ['~'] * 5
    body = '\n'.join(f"{ln:<70}" for ln in lines)
    return (
        f"{body}\n"
        f"~\n"
        f"~\n"
        f"~\n"
        f"\"{name}\" {'[New]' if not content else f'{len(content.splitlines())}L, {len(content)}B'}"
        f"                                                   1,1           All\n"
        f"{C.DIM}[mini_shell] Vim is simulated. Press Ctrl+C in a real vim to exit.{C.R}\n"
    ), '', 0


def _deco_vi(sh, args, stdin):
    return _deco_vim(sh, args, stdin)


def _deco_nano(sh, args, stdin):
    files = [a for a in args if not a.startswith('-')]
    name = files[0] if files else ''
    return (
        f"  GNU nano 6.2                                   {name}\n"
        + "\n" * 18 +
        f"^G Help      ^O Write Out  ^W Where Is   ^K Cut        ^T Execute\n"
        f"^X Exit      ^R Read File  ^\\ Replace    ^U Paste      ^J Justify\n"
        f"{C.DIM}[mini_shell] nano is simulated.{C.R}\n"
    ), '', 0


def _deco_less(sh, args, stdin):
    files = [a for a in args if not a.startswith('-')]
    if files:
        node = sh.get(files[0])
        if node is not None and node.kind == 'file':
            return node.content, '', 0
    return stdin, '', 0


def _deco_more(sh, args, stdin):
    return _deco_less(sh, args, stdin)


def _deco_python(sh, args, stdin):
    if not args:
        return (f"Python 3.10.12 (main, Nov 20 2023, 15:14:05) [GCC 11.4.0] "
                f"on linux\nType \"help\", \"copyright\", \"credits\" or \"license\" "
                f"for more information.\n>>> {C.DIM}(interactive mode not supported){C.R}\n"), '', 0
    if args[0] == '--version' or args[0] == '-V':
        return 'Python 3.10.12\n', '', 0
    files = [a for a in args if not a.startswith('-')]
    if files:
        node = sh.get(files[0])
        if node is None:
            return '', f"python3: can't open file '{files[0]}': [Errno 2] No such file or directory\n", 2
        return '', '', 0
    return '', '', 0


def _deco_pip(sh, args, stdin):
    if not args or args[0] == '--version':
        return "pip 22.0.2 from /usr/lib/python3/dist-packages/pip (python 3.10)\n", '', 0
    if args[0] == 'list':
        return (
            "Package    Version\n"
            "---------- -------\n"
            "pip        22.0.2\n"
            "setuptools 59.6.0\n"
            "wheel      0.37.1\n"
        ), '', 0
    if args[0] in ('install', 'uninstall'):
        pkgs = [a for a in args[1:] if not a.startswith('-')]
        pkg = pkgs[0] if pkgs else 'package'
        if args[0] == 'install':
            return (
                f"Collecting {pkg}\n"
                f"  Downloading {pkg}-1.0.0-py3-none-any.whl (10 kB)\n"
                f"Installing collected packages: {pkg}\n"
                f"Successfully installed {pkg}-1.0.0\n"
            ), '', 0
        return f"Successfully uninstalled {pkg}-1.0.0\n", '', 0
    return '', '', 0


def _deco_gcc(sh, args, stdin):
    if '-v' in args or '--version' in args:
        return ("gcc (Ubuntu 11.4.0-1ubuntu1~22.04) 11.4.0\n"
                "Copyright (C) 2021 Free Software Foundation, Inc.\n"), '', 0
    files = [a for a in args if not a.startswith('-')]
    if files:
        node = sh.get(files[0])
        if node is None:
            return '', f"gcc: error: {files[0]}: No such file or directory\n", 1
        return '', '', 0
    return '', 'gcc: fatal error: no input files\ncompilation terminated.\n', 1


def _deco_make(sh, args, stdin):
    target = [a for a in args if not a.startswith('-')]
    t = target[0] if target else 'all'
    if t == 'clean':
        return "cleaned\n", '', 0
    return "building demo...\nok\n", '', 0


def _deco_tar(sh, args, stdin):
    if '-t' in args or '--list' in args:
        return "demo/\ndemo/main.py\ndemo/README.md\n", '', 0
    return '', '', 0


def _deco_zip(sh, args, stdin):
    files = [a for a in args if not a.startswith('-')]
    if len(files) < 2:
        return '', 'zip error: Nothing to do!\n', 12
    return f"  adding: {files[1]} (deflated 42%)\n", '', 0


def _deco_unzip(sh, args, stdin):
    return "Archive:  archive.zip\n  inflating: file.txt\n", '', 0


def _deco_gzip(sh, args, stdin):
    return '', '', 0


def _deco_lsof(sh, args, stdin):
    return (
        "COMMAND    PID USER   FD   TYPE DEVICE SIZE/OFF NODE NAME\n"
        "systemd      1 root  cwd    DIR    8,1     4096    2 /\n"
        "sshd       412 root    3u  IPv4  18274      0t0  TCP *:22 (LISTEN)\n"
        "nginx      520 root    6u  IPv4  19283      0t0  TCP *:80 (LISTEN)\n"
        "python3   1588 user    3r   REG    8,1     2345  123 /home/user/hello.txt\n"
    ), '', 0


def _deco_lsblk(sh, args, stdin):
    return (
        "NAME   MAJ:MIN RM   SIZE RO TYPE MOUNTPOINTS\n"
        "sda      8:0    0    50G  0 disk\n"
        "├─sda1   8:1    0  49.9G  0 part /\n"
        "└─sda15  8:15   0   106M  0 part /boot/efi\n"
        "sr0     11:0    1  1024M  0 rom\n"
    ), '', 0


def _deco_mount(sh, args, stdin):
    return (
        "sysfs on /sys type sysfs (rw,nosuid,nodev,noexec,relatime)\n"
        "proc on /proc type proc (rw,nosuid,nodev,noexec,relatime)\n"
        "udev on /dev type devtmpfs (rw,nosuid,relatime,size=4025080k,nr_inodes=1006270,mode=755)\n"
        "/dev/sda1 on / type ext4 (rw,relatime)\n"
        "tmpfs on /run type tmpfs (rw,nosuid,nodev,noexec,relatime,size=812800k,mode=755)\n"
    ), '', 0


def _deco_umount(sh, args, stdin):
    return '', 'umount: only root can use "--all" option\n', 1


def _deco_iptables(sh, args, stdin):
    return (
        "Chain INPUT (policy ACCEPT)\n"
        "target     prot opt source               destination\n"
        "ACCEPT     tcp  --  0.0.0.0/0            0.0.0.0/0            tcp dpt:22\n"
        "ACCEPT     tcp  --  0.0.0.0/0            0.0.0.0/0            tcp dpt:80\n\n"
        "Chain FORWARD (policy ACCEPT)\n"
        "target     prot opt source               destination\n\n"
        "Chain OUTPUT (policy ACCEPT)\n"
        "target     prot opt source               destination\n"
    ), '', 0


def _deco_nmap(sh, args, stdin):
    host = [a for a in args if not a.startswith('-')]
    host = host[-1] if host else 'localhost'
    return (
        f"Starting Nmap 7.80 ( https://nmap.org ) at {time.strftime('%Y-%m-%d %H:%M')} CST\n"
        f"Nmap scan report for {host} ({fake_ip(host)})\n"
        "Host is up (0.00012s latency).\n"
        "Not shown: 997 closed ports\n"
        "PORT   STATE SERVICE\n"
        "22/tcp open  ssh\n"
        "80/tcp open  http\n"
        "443/tcp open https\n\n"
        "Nmap done: 1 IP address (1 host up) scanned in 0.15 seconds\n"
    ), '', 0


def _deco_dmesg(sh, args, stdin):
    return (
        "[    0.000000] Linux version 5.15.0-91-generic (buildd@lcy02) "
        "(gcc 11.4.0) #101-Ubuntu SMP\n"
        "[    0.000000] Command line: BOOT_IMAGE=/vmlinuz-5.15.0-91-generic root=/dev/sda1 ro quiet\n"
        "[    0.012345] Memory: 7895236K/8388608K available\n"
        "[    0.123456] CPU0: Intel(R) Core(TM) i7-8700 CPU @ 3.20GHz\n"
        "[    1.234567] EXT4-fs (sda1): mounted filesystem with ordered data mode\n"
        "[    2.345678] systemd[1]: systemd 249.11-0ubuntu3.9 running in system mode.\n"
    ), '', 0


def _deco_journalctl(sh, args, stdin):
    now = time.strftime('%b %d %H:%M:%S')
    return (
        f"{now} ubuntu systemd[1]: Started OpenBSD Secure Shell server.\n"
        f"{now} ubuntu sshd[412]: Server listening on 0.0.0.0 port 22.\n"
        f"{now} ubuntu systemd[1]: Started A high performance web server.\n"
        f"{now} ubuntu nginx[520]: nginx: configuration file /etc/nginx/nginx.conf test is successful\n"
    ), '', 0


def _deco_docker(sh, args, stdin):
    if not args:
        return (
            "Usage:  docker [OPTIONS] COMMAND\n\n"
            "Common Commands:\n"
            "  run     Create and run a new container from an image\n"
            "  ps      List containers\n"
            "  images  List images\n"
            "  pull    Download an image from a registry\n"
        ), '', 0
    if args[0] == 'ps':
        return (
            "CONTAINER ID   IMAGE          COMMAND                  CREATED        STATUS        PORTS                  NAMES\n"
            "a1b2c3d4e5f6   nginx:latest   \"/docker-entrypoint.…\"   2 hours ago    Up 2 hours    0.0.0.0:8080->80/tcp   web\n"
            "f6e5d4c3b2a1   redis:7        \"docker-entrypoint.s…\"   2 hours ago    Up 2 hours    6379/tcp               cache\n"
        ), '', 0
    if args[0] == 'images':
        return (
            "REPOSITORY   TAG       IMAGE ID       CREATED       SIZE\n"
            "nginx        latest    605c77e624dd   2 weeks ago   141MB\n"
            "redis        7         7614ae9453d1   2 weeks ago   113MB\n"
            "ubuntu       22.04     ba6acccedd29   3 weeks ago   77.8MB\n"
        ), '', 0
    return '', '', 0


def _deco_kubectl(sh, args, stdin):
    if not args:
        return (
            "kubectl controls the Kubernetes cluster manager.\n\n"
            "Basic Commands:\n"
            "  get         Display one or many resources\n"
            "  describe    Show details of a specific resource\n"
            "  apply       Apply a configuration to a resource\n"
        ), '', 0
    if args[0] == 'get':
        return (
            "NAME                     READY   STATUS    RESTARTS   AGE\n"
            "nginx-6799fc88d8-8x2k9   1/1     Running   0          2h\n"
            "redis-5f4d9c8b7d-pq3mz   1/1     Running   0          2h\n"
        ), '', 0
    return '', '', 0


def _deco_node(sh, args, stdin):
    if '--version' in args or '-v' in args:
        return 'v18.19.0\n', '', 0
    return '', 'Welcome to Node.js v18.19.0.\nType ".help" for more information.\n', 0


def _deco_npm(sh, args, stdin):
    if '--version' in args or '-v' in args:
        return '9.2.0\n', '', 0
    if args and args[0] == 'list':
        return "demo@1.0.0 /home/user/projects/demo\n└── (empty)\n", '', 0
    return '', '', 0


def _deco_java(sh, args, stdin):
    return ('openjdk version "17.0.9" 2023-10-17\n'
            'OpenJDK Runtime Environment (build 17.0.9+9-Ubuntu-122.04)\n'
            'OpenJDK 64-Bit Server VM (build 17.0.9+9-Ubuntu-122.04, mixed mode)\n'), '', 0


def _deco_go(sh, args, stdin):
    return 'go version go1.21.5 linux/amd64\n', '', 0


def _deco_mysql(sh, args, stdin):
    return '', "ERROR 2002 (HY000): Can't connect to local MySQL server through socket '/var/run/mysqld/mysqld.sock' (2)\n", 1


def _deco_psql(sh, args, stdin):
    return '', 'psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed\n', 2


def _deco_redis_cli(sh, args, stdin):
    return '', "Could not connect to Redis at 127.0.0.1:6379: Connection refused\n", 1


def _deco_crontab(sh, args, stdin):
    if args and args[0] == '-l':
        return ("# m h  dom mon dow   command\n"
                "0 3 * * * /usr/bin/apt-get update > /dev/null 2>&1\n"), '', 0
    return '', '', 0


def _deco_useradd(sh, args, stdin):
    return '', '', 0


def _deco_passwd(sh, args, stdin):
    return '', 'passwd: Authentication token manipulation error\npasswd: password unchanged\n', 1


def _deco_fdisk(sh, args, stdin):
    return (
        "Disk /dev/sda: 50 GiB, 53687091200 bytes, 104857600 sectors\n"
        "Units: sectors of 1 * 512 = 512 bytes\n"
        "Sector size (logical/physical): 512 bytes / 512 bytes\n\n"
        "Device     Boot Start       End   Sectors Size Id Type\n"
        "/dev/sda1  *     2048 104855551 104853504  50G 83 Linux\n"
        "/dev/sda15     104855552 104857599      2048   1M ef EFI (FAT-12/16/32)\n"
    ), '', 0


def _deco_dd(sh, args, stdin):
    return '', (
        "dd: failed to open '/dev/zero': Permission denied\n"
    ), 1


def _deco_strace(sh, args, stdin):
    return (
        "execve(\"/bin/true\", [\"true\"], 0x7ffd...) = 0\n"
        "arch_prctl(ARCH_SET_FS, 0x7f...) = 0\n"
        "exit_group(0)                           = ?\n"
        "+++ exited with 0 +++\n"
    ), '', 0


def _deco_gdb(sh, args, stdin):
    return (
        "GNU gdb (Ubuntu 12.1-0ubuntu1~22.04) 12.1\n"
        "Copyright (C) 2022 Free Software Foundation, Inc.\n"
        "Type \"show copying\" and \"show warranty\" for details.\n"
        "This GDB was configured as \"x86_64-linux-gnu\".\n"
        "(gdb) quit\n"
    ), '', 0


def _deco_ldd(sh, args, stdin):
    files = [a for a in args if not a.startswith('-')]
    if not files:
        return '', 'ldd: missing file arguments\n', 1
    return (
        "\tlinux-vdso.so.1 (0x00007ffd...)\n"
        "\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f...)\n"
        "\t/lib64/ld-linux-x86-64.so.2 (0x00007f...)\n"
    ), '', 0


def _deco_route(sh, args, stdin):
    return (
        "Kernel IP routing table\n"
        "Destination     Gateway         Genmask         Flags Metric Ref    Use Iface\n"
        "0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 eth0\n"
        "192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 eth0\n"
    ), '', 0


def _deco_ip(sh, args, stdin):
    return _deco_ifconfig(sh, args, stdin)


def _deco_traceroute(sh, args, stdin):
    host = [a for a in args if not a.startswith('-')]
    host = host[0] if host else 'example.com'
    return (
        f"traceroute to {host} ({fake_ip(host)}), 30 hops max, 60 byte packets\n"
        " 1  _gateway (192.168.1.1)  1.234 ms  1.456 ms  1.678 ms\n"
        " 2  10.0.0.1 (10.0.0.1)  5.678 ms  5.890 ms  6.012 ms\n"
        " 3  * * *\n"
        f" 4  {host} ({fake_ip(host)})  23.456 ms  23.789 ms  24.012 ms\n"
    ), '', 0


def _deco_dig(sh, args, stdin):
    host = [a for a in args if not a.startswith('-')]
    host = host[-1] if host else 'example.com'
    return (
        f"\n; <<>> DiG 9.18.18-0ubuntu0.22.04.1-Ubuntu <<>> {host}\n"
        ";; global options: +cmd\n"
        ";; Got answer:\n"
        f";; QUESTION SECTION:\n;{host}.\t\t\tIN\tA\n\n"
        ";; ANSWER SECTION:\n"
        f"{host}.\t\t3600\tIN\tA\t{fake_ip(host)}\n\n"
        ";; Query time: 12 msec\n"
        ";; SERVER: 127.0.0.53#53(127.0.0.53) (UDP)\n"
    ), '', 0


def _deco_nslookup(sh, args, stdin):
    host = [a for a in args if not a.startswith('-')]
    host = host[0] if host else 'example.com'
    return (
        "Server:\t\t127.0.0.53\n"
        "Address:\t127.0.0.53#53\n\n"
        f"Non-authoritative answer:\n"
        f"Name:\t{host}\n"
        f"Address: {fake_ip(host)}\n"
    ), '', 0


def _deco_screen(sh, args, stdin):
    return '', "Cannot open your terminal '/dev/pts/0' - please check.\n", 1


def _deco_tmux(sh, args, stdin):
    if not args:
        return '', 'usage: tmux [-2CDluvV] [-c shell-command] [-f file] [-L socket-name]\n', 1
    return '', '', 0


def _deco_firewall_cmd(sh, args, stdin):
    return '', 'Authorization failed.\n', 252


def _deco_ufw(sh, args, stdin):
    if not args or args[0] == 'status':
        return "Status: active\n\nTo                         Action      From\n--                         ------      ----\n22/tcp                     ALLOW       Anywhere\n80/tcp                     ALLOW       Anywhere\n", '', 0
    return '', '', 0


def _deco_tcpdump(sh, args, stdin):
    return (
        "tcpdump: verbose output suppressed, use -v[v]... for full protocol decode\n"
        "listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes\n"
        f"{time.strftime('%H:%M:%S')}.123456 IP 192.168.1.100.54321 > 142.250.72.14.443: Flags [P.], "
        "seq 1:100, ack 1, win 501, length 99\n"
        "4 packets captured\n4 packets received by filter\n0 packets dropped by kernel\n"
    ), '', 0


def _deco_systemd_analyze(sh, args, stdin):
    return "Startup finished in 3.456s (kernel) + 12.345s (userspace) = 15.801s\n", '', 0


def _deco_echo_error(sh, args, stdin):
    return '', '', 0


# 装饰命令表
DECORATIVE = {
    'top': _deco_top, 'htop': _deco_top,
    'ping': _deco_ping,
    'ifconfig': _deco_ifconfig, 'ip': _deco_ip,
    'netstat': _deco_netstat, 'ss': _deco_ss,
    'curl': _deco_curl, 'wget': _deco_wget,
    'ssh': _deco_ssh, 'scp': _deco_scp, 'rsync': _deco_rsync,
    'apt': _deco_apt, 'apt-get': _deco_apt, 'dpkg': _deco_apt,
    'systemctl': _deco_systemctl, 'service': _deco_systemctl,
    'git': _deco_git,
    'vim': _deco_vim, 'vi': _deco_vim, 'nano': _deco_nano,
    'emacs': _deco_nano,
    'less': _deco_less, 'more': _deco_more,
    'python': _deco_python, 'python3': _deco_python,
    'pip': _deco_pip, 'pip3': _deco_pip,
    'gcc': _deco_gcc, 'g++': _deco_gcc, 'cc': _deco_gcc,
    'make': _deco_make, 'cmake': _deco_make,
    'tar': _deco_tar, 'zip': _deco_zip, 'unzip': _deco_unzip,
    'gzip': _deco_gzip,
    'lsof': _deco_lsof,
    'lsblk': _deco_lsblk,
    'mount': _deco_mount, 'umount': _deco_umount,
    'iptables': _deco_iptables,
    'nmap': _deco_nmap,
    'dmesg': _deco_dmesg,
    'journalctl': _deco_journalctl,
    'docker': _deco_docker,
    'kubectl': _deco_kubectl,
    'node': _deco_node, 'npm': _deco_npm,
    'java': _deco_java, 'javac': _deco_java,
    'go': _deco_go,
    'mysql': _deco_mysql, 'psql': _deco_psql,
    'redis-cli': _deco_redis_cli,
    'crontab': _deco_crontab,
    'useradd': _deco_useradd, 'userdel': _deco_useradd,
    'passwd': _deco_passwd,
    'fdisk': _deco_fdisk, 'dd': _deco_dd,
    'strace': _deco_strace, 'ltrace': _deco_strace,
    'gdb': _deco_gdb,
    'ldd': _deco_ldd,
    'route': _deco_route,
    'traceroute': _deco_traceroute,
    'dig': _deco_dig, 'nslookup': _deco_nslookup,
    'screen': _deco_screen, 'tmux': _deco_tmux,
    'firewall-cmd': _deco_firewall_cmd, 'ufw': _deco_ufw,
    'tcpdump': _deco_tcpdump,
    'systemd-analyze': _deco_systemd_analyze,
    'reboot': lambda sh, a, s: ('', 'reboot: Operation not permitted\n', 1),
    'shutdown': lambda sh, a, s: ('', 'shutdown: Operation not permitted\n', 1),
    'poweroff': lambda sh, a, s: ('', 'poweroff: Operation not permitted\n', 1),
    'who': lambda sh, a, s: ("user     pts/0        2023-12-01 09:01 (:0)\n", '', 0),
    'w': lambda sh, a, s: (
        " 09:30:00 up  2:30,  1 user,  load average: 0.08, 0.03, 0.01\n"
        "USER     TTY      FROM             LOGIN@   IDLE   JCPU   PCPU WHAT\n"
        "user     pts/0    :0               09:01    0.00s  0.12s  0.01s bash\n"
    , '', 0),
    'last': lambda sh, a, s: (
        "user     pts/0        :0               Fri Dec  1 09:01   still logged in\n"
        "reboot   system boot  5.15.0-91-generi Fri Dec  1 08:58   still running\n"
    , '', 0),
    'uptime': lambda sh, a, s: sh.c_uptime(a, s),
}


# ============================================================
#  man 手册(简版)
# ============================================================
MAN_DB = {
    'ls': "LS(1)  User Commands  LS(1)\n\nNAME\n    ls - list directory contents\n\n"
          "SYNOPSIS\n    ls [OPTION]... [FILE]...\n\n"
          "OPTIONS\n    -a, --all       do not ignore entries starting with .\n"
          "    -l              use a long listing format\n"
          "    -h, --human-readable  with -l, print sizes like 1K 234M 2G\n"
          "    -R              list subdirectories recursively\n"
          "    -t              sort by time, newest first\n",
    'cd': "CD(1)  Bash Builtins  CD(1)\n\nNAME\n    cd - Change the shell working directory\n\n"
          "SYNOPSIS\n    cd [-L|[-P [-e]] [-@]] [dir]\n",
    'cat': "CAT(1)  User Commands  CAT(1)\n\nNAME\n    cat - concatenate files and print on the standard output\n\n"
           "SYNOPSIS\n    cat [OPTION]... [FILE]...\n",
    'echo': "ECHO(1)  User Commands  ECHO(1)\n\nNAME\n    echo - display a line of text\n\n"
            "SYNOPSIS\n    echo [SHORT-OPTION]... [STRING]...\n",
    'grep': "GREP(1)  User Commands  GREP(1)\n\nNAME\n    grep - print lines that match patterns\n\n"
            "SYNOPSIS\n    grep [OPTION...] PATTERNS [FILE...]\n",
    'find': "FIND(1)  General Commands Manual  FIND(1)\n\nNAME\n    find - search for files in a directory hierarchy\n",
    'rm': "RM(1)  User Commands  RM(1)\n\nNAME\n    rm - remove files or directories\n\n"
          "OPTIONS\n    -r, -R  remove directories and their contents recursively\n"
          "    -f      ignore nonexistent files and arguments\n",
    'cp': "CP(1)  User Commands  CP(1)\n\nNAME\n    cp - copy files and directories\n",
    'mv': "MV(1)  User Commands  MV(1)\n\nNAME\n    mv - move (rename) files\n",
    'mkdir': "MKDIR(1)  User Commands  MKDIR(1)\n\nNAME\n    mkdir - make directories\n",
    'touch': "TOUCH(1)  User Commands  TOUCH(1)\n\nNAME\n    touch - change file timestamps\n",
    'chmod': "CHMOD(1)  User Commands  CHMOD(1)\n\nNAME\n    chmod - change file mode bits\n",
    'ps': "PS(1)  User Commands  PS(1)\n\nNAME\n    ps - report a snapshot of the current processes\n",
    'top': "TOP(1)  User Commands  TOP(1)\n\nNAME\n    top - display Linux processes\n",
    'pwd': "PWD(1)  Bash Builtins  PWD(1)\n\nNAME\n    pwd - print name of current/working directory\n",
}


# ============================================================
#  启动
# ============================================================
BANNER = f"""{C.BCYN}Welcome to Ubuntu 22.04.3 LTS (GNU/Linux 5.15.0-91-generic x86_64){C.R}

 * Documentation:  https://help.ubuntu.com
 * Management:     https://landscape.canonical.com
 * Support:        https://ubuntu.com/advantage

  System information as of {time.strftime('%a %b %d %H:%M:%S %Z %Y')}

  System load:  0.08               Processes:             128
  Usage of /:   38.0% of 49.98GB   Users logged in:       1
  Memory usage: 27%                IPv4 address for eth0: 192.168.1.100
  Swap usage:   0%

0 updates can be applied immediately.

{C.DIM}这是 py linux 一个由Python实现的 仿Linux 
输入 {C.R}{C.YEL}help{C.R}{C.DIM} 查看内置命令，{C.R}{C.YEL}exit{C.R}{C.DIM} 退出。{C.R}
"""


def main():
    sh = Shell()
    sys.stdout.write(BANNER + '\n')
    try:
        sh.run()
    except KeyboardInterrupt:
        print()
    sys.stdout.write('\n')


if __name__ == '__main__':
    main()