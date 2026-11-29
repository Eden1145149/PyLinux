#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pylinux 一个由python实现的仿Linux OS
请勿二改 作者抖音号：Pylinux_Official
部分灵感来源：Ubuntu
当前版本:PyLinux正式版v1_26_10_18
新增:busybox(仿的),开机kernel自检(只是动画),plv命令,su/sudo切换
注：sudo密码为root 也可以在第2028行自行修改
我猜肯定有人不看这里 然后跑去跟作者说不知道在哪里改sudo密码👁️👅👁️
声明：部分功能由ai制作呀 比如：开机kernel自检
"""

import sys, os, re, time, copy, random, fnmatch, hashlib, calendar
import base64 as b64mod

try:
    import readline
except ImportError:
    readline = None


# ============================================================
#  颜色
# ============================================================
class C:
    R = '\033[0m'; B = '\033[1m'; DIM = '\033[2m'
    RED = '\033[31m'; GRN = '\033[32m'; YEL = '\033[33m'; BLU = '\033[34m'
    MAG = '\033[35m'; CYN = '\033[36m'; WHT = '\033[37m'
    BBLU = '\033[1;34m'; BGRN = '\033[1;32m'; BRED = '\033[1;31m'; BCYN = '\033[1;36m'


# ============================================================
#  虚拟文件系统
# ============================================================
class Node:
    def __init__(self, name, kind='dir', content='', perm=None,
                 owner='root', group='root', target=None):
        self.name = name; self.kind = kind; self.content = content
        self.perm = perm if perm is not None else ('755' if kind == 'dir' else '644')
        self.owner = owner; self.group = group; self.target = target
        self.mtime = time.time(); self.children = {}

    def __repr__(self):
        return f"<{self.kind} {self.name}>"


def d(name, *children, perm=None, owner='root', group='root'):
    n = Node(name, 'dir', perm=perm, owner=owner, group=group)
    for ch in children: n.children[ch.name] = ch
    return n

def f(name, content='', perm=None, owner='root', group='root'):
    return Node(name, 'file', content=content, perm=perm, owner=owner, group=group)

def l(name, target, perm='777'):
    return Node(name, 'link', content=target, perm=perm)


# ============================================================
#  BusyBox applet 列表
# ============================================================
BUSYBOX_APPLETS = [
    '[', '[[', 'acpid', 'addgroup', 'adduser', 'adjtimex', 'ar', 'arp', 'arping',
    'ash', 'awk', 'base64', 'basename', 'bc', 'beep', 'blkdiscard', 'blkid',
    'blockdev', 'brctl', 'bunzip2', 'bzcat', 'bzip2', 'cal', 'cat', 'chgrp',
    'chmod', 'chown', 'chpasswd', 'chpst', 'chroot', 'chrt', 'chvt', 'cksum',
    'clear', 'cmp', 'comm', 'cp', 'cpio', 'crond', 'crontab', 'cryptpw',
    'cut', 'dc', 'dd', 'deallocvt', 'delgroup', 'deluser', 'depmod', 'devmem',
    'df', 'diff', 'dirname', 'dmesg', 'dnsdomainname', 'dos2unix', 'dpkg',
    'du', 'dumpkmap', 'dumpleases', 'echo', 'ed', 'egrep', 'eject', 'env',
    'ether-wake', 'expand', 'expr', 'factor', 'fallocate', 'false', 'fatattr',
    'fbset', 'fbsplash', 'fdflush', 'fdformat', 'fdisk', 'fgrep', 'find',
    'findfs', 'flock', 'fold', 'free', 'freeramdisk', 'fsck', 'fsck.minix',
    'fstrim', 'fsync', 'ftpd', 'ftpget', 'ftpput', 'fuser', 'getopt', 'getty',
    'grep', 'groups', 'gunzip', 'gzip', 'halt', 'hd', 'hdparm', 'head',
    'hexdump', 'hexedit', 'hostid', 'hostname', 'httpd', 'hush', 'hwclock',
    'id', 'ifconfig', 'ifdown', 'ifenslave', 'ifup', 'init', 'inotifyd',
    'insmod', 'install', 'ionice', 'iostat', 'ip', 'ipaddr', 'ipcalc',
    'ipcrm', 'ipcs', 'iplink', 'ipneigh', 'iproute', 'iprule', 'iptunnel',
    'kbd_mode', 'kill', 'killall', 'killall5', 'klogd', 'less', 'link',
    'linux32', 'linux64', 'ln', 'loadfont', 'loadkmap', 'logger', 'login',
    'logname', 'losetup', 'ls', 'lsmod', 'lsof', 'lspci', 'lsscsi', 'lsusb',
    'lzcat', 'lzma', 'lzop', 'lzopcat', 'md5sum', 'mdev', 'mesg', 'microcom',
    'mkdir', 'mkdosfs', 'mke2fs', 'mkfifo', 'mkfs.ext2', 'mkfs.minix',
    'mkfs.vfat', 'mknod', 'mkpasswd', 'mkswap', 'mktemp', 'modinfo',
    'modprobe', 'more', 'mount', 'mountpoint', 'mpstat', 'mv', 'nameif',
    'nbd-client', 'nc', 'netstat', 'nice', 'nl', 'nmeter', 'nohup', 'nproc',
    'nsenter', 'nslookup', 'ntpd', 'od', 'openvt', 'partprobe', 'passwd',
    'paste', 'patch', 'pgrep', 'pidof', 'ping', 'ping6', 'pivot_root',
    'pkill', 'pmap', 'poweroff', 'powertop', 'printenv', 'printf', 'ps',
    'pscan', 'pstree', 'pwd', 'pwdx', 'raidautorun', 'rdate', 'rdev',
    'readahead', 'readlink', 'realpath', 'reboot', 'reformime', 'remove-shell',
    'renice', 'reset', 'resize', 'rev', 'rfkill', 'rm', 'rmdir', 'rmmod',
    'route', 'rpm', 'rpm2cpio', 'rtcwake', 'run-init', 'run-parts',
    'runlevel', 'runsv', 'runsvdir', 'rx', 'script', 'scriptreplay', 'sed',
    'sendmail', 'seq', 'setarch', 'setconsole', 'setfont', 'setkeycodes',
    'setlogcons', 'setpriv', 'setserial', 'setsid', 'setuidgid', 'sh',
    'sha1sum', 'sha256sum', 'sha3sum', 'sha512sum', 'showkey', 'shred',
    'shuf', 'slattach', 'sleep', 'smemcap', 'softlimit', 'sort', 'split',
    'start-stop-daemon', 'stat', 'strings', 'stty', 'su', 'sulogin', 'sum',
    'sv', 'svc', 'svlogd', 'swapoff', 'swapon', 'switch_root', 'sync',
    'sysctl', 'syslogd', 'tac', 'tail', 'tar', 'taskset', 'tc', 'tcpsvd',
    'tee', 'telnet', 'telnetd', 'test', 'tftp', 'tftpd', 'time', 'timeout',
    'top', 'touch', 'tr', 'traceroute', 'traceroute6', 'true', 'truncate',
    'ts', 'tsort', 'tty', 'ttysize', 'tunctl', 'udhcpc', 'udhcpd', 'udpsvd',
    'uevent', 'umount', 'uname', 'unexpand', 'uniq', 'unix2dos', 'unlink',
    'unlzma', 'unshare', 'unxz', 'unzip', 'uptime', 'users', 'usleep',
    'uudecode', 'uuencode', 'vconfig', 'vi', 'vlock', 'volname', 'watch',
    'watchdog', 'wc', 'wget', 'which', 'who', 'whoami', 'whois', 'xargs',
    'xxd', 'xzcat', 'yes', 'zcat', 'zcip',
]


BUSYBOX_DISPATCH = {
    'egrep': ('cmd', 'grep'), 'fgrep': ('cmd', 'grep'),
    'unlink': ('cmd', 'rm'), 'install': ('cmd', 'cp'),
    'chgrp': ('cmd', 'chown'), 'killall5': ('cmd', 'kill'),
    'arch': ('cmd', 'uname'), 'reset': ('cmd', 'clear'),
    '[': ('cmd', 'test'), 'test': ('cmd', 'test'),
    'xxd': ('cmd', 'hexdump'), 'od': ('cmd', 'hexdump'),
    'ping': ('deco', '_deco_ping'), 'ping6': ('deco', '_deco_ping'),
    'ifconfig': ('deco', '_deco_ifconfig'), 'ip': ('deco', '_deco_ip'),
    'netstat': ('deco', '_deco_netstat'), 'ss': ('deco', '_deco_ss'),
    'route': ('deco', '_deco_route'), 'iproute': ('deco', '_deco_route'),
    'wget': ('deco', '_deco_wget'), 'nslookup': ('deco', '_deco_nslookup'),
    'traceroute': ('deco', '_deco_traceroute'), 'traceroute6': ('deco', '_deco_traceroute'),
    'dmesg': ('deco', '_deco_dmesg'), 'top': ('deco', '_deco_top'),
    'mpstat': ('deco', '_deco_top'), 'iostat': ('deco', '_deco_top'),
    'mount': ('deco', '_deco_mount'), 'umount': ('deco', '_deco_mount'),
    'lsblk': ('deco', '_deco_lsblk'), 'iptables': ('deco', '_deco_iptables'),
    'crontab': ('deco', '_deco_crontab'), 'crond': ('deco', '_deco_crontab'),
    'passwd': ('deco', '_deco_passwd'), 'fdisk': ('deco', '_deco_fdisk'),
    'lsof': ('deco', '_deco_lsof'), 'journalctl': ('deco', '_deco_journalctl'),
    'tar': ('deco', '_deco_tar'), 'unzip': ('deco', '_deco_unzip'),
    'zip': ('deco', '_deco_zip'), 'less': ('deco', '_deco_less'),
    'more': ('deco', '_deco_less'), 'vi': ('deco', '_deco_vim'),
    'dpkg': ('deco', '_deco_apt'),
    'yes': ('bb', 'c_bb_yes'), 'usleep': ('bb', 'c_bb_usleep'),
    'factor': ('bb', 'c_bb_factor'), 'dc': ('bb', 'c_bb_dc'),
    'timeout': ('bb', 'c_bb_timeout'),
    'cksum': ('bb', 'c_bb_cksum'), 'sum': ('bb', 'c_bb_sum'),
    'cmp': ('bb', 'c_bb_cmp'), 'comm': ('bb', 'c_bb_comm'),
    'paste': ('bb', 'c_bb_paste'), 'split': ('bb', 'c_bb_split'),
    'sha1sum': ('bb', 'c_bb_sha1sum'), 'sha512sum': ('bb', 'c_bb_sha512sum'),
    'sha3sum': ('bb', 'c_bb_sha3sum'),
    'mktemp': ('bb', 'c_bb_mktemp'), 'uuidgen': ('bb', 'c_bb_uuidgen'),
    'pidof': ('bb', 'c_bb_pidof'), 'pgrep': ('bb', 'c_bb_pgrep'),
    'pstree': ('bb', 'c_bb_pstree'), 'pkill': ('bb', 'c_bb_pgrep_kill'),
    'lsmod': ('bb', 'c_bb_lsmod'), 'insmod': ('bb', 'c_bb_insmod'),
    'rmmod': ('bb', 'c_bb_rmmod'), 'modprobe': ('bb', 'c_bb_modprobe'),
    'modinfo': ('bb', 'c_bb_modinfo'), 'depmod': ('bb', 'c_bb_depmod'),
    'syslogd': ('bb', 'c_bb_syslogd'), 'klogd': ('bb', 'c_bb_klogd'),
    'logger': ('bb', 'c_bb_logger'),
    'httpd': ('bb', 'c_bb_httpd'), 'ftpd': ('bb', 'c_bb_httpd'),
    'telnetd': ('bb', 'c_bb_httpd'), 'tftpd': ('bb', 'c_bb_httpd'),
    'nc': ('bb', 'c_bb_nc'),
    'arp': ('bb', 'c_bb_arp'), 'arping': ('bb', 'c_bb_arping'),
    'brctl': ('bb', 'c_bb_brctl'), 'vconfig': ('bb', 'c_bb_vconfig'),
    'ipcalc': ('bb', 'c_bb_ipcalc'),
    'hostid': ('bb', 'c_bb_hostid'), 'logname': ('bb', 'c_bb_logname'),
    'sync': ('bb', 'c_bb_sync'), 'fsync': ('bb', 'c_bb_sync'),
    'swapon': ('bb', 'c_bb_swapon'), 'swapoff': ('bb', 'c_bb_swapoff'),
    'blkid': ('bb', 'c_bb_blkid'), 'blockdev': ('bb', 'c_bb_blockdev'),
    'hdparm': ('bb', 'c_bb_hdparm'), 'fstrim': ('bb', 'c_bb_fstrim'),
    'fsck': ('bb', 'c_bb_fsck'),
    'mkfs.ext2': ('bb', 'c_bb_mkfs'), 'mkfs.minix': ('bb', 'c_bb_mkfs'),
    'mkfs.vfat': ('bb', 'c_bb_mkfs'), 'mkdosfs': ('bb', 'c_bb_mkfs'),
    'mke2fs': ('bb', 'c_bb_mkfs'), 'mkswap': ('bb', 'c_bb_mkswap'),
    'partprobe': ('bb', 'c_bb_partprobe'), 'losetup': ('bb', 'c_bb_losetup'),
    'mknod': ('bb', 'c_bb_mknod'), 'mkfifo': ('bb', 'c_bb_mkfifo'),
    'ash': ('bb', 'c_bb_ash'), 'sh': ('bb', 'c_bb_ash'),
    'hush': ('bb', 'c_bb_ash'),
    'nohup': ('bb', 'c_bb_nohup'), 'nice': ('bb', 'c_bb_nice'),
    'renice': ('bb', 'c_bb_renice'), 'setsid': ('bb', 'c_bb_setsid'),
    'flock': ('bb', 'c_bb_flock'), 'taskset': ('bb', 'c_bb_taskset'),
    'nproc': ('bb', 'c_bb_nproc'),
    'showkey': ('bb', 'c_bb_showkey'), 'loadkmap': ('bb', 'c_bb_loadkmap'),
    'dumpkmap': ('bb', 'c_bb_dumpkmap'), 'setkeycodes': ('bb', 'c_bb_setkeycodes'),
    'kbd_mode': ('bb', 'c_bb_kbd_mode'),
    'openvt': ('bb', 'c_bb_openvt'), 'deallocvt': ('bb', 'c_bb_deallocvt'),
    'chvt': ('bb', 'c_bb_chvt'),
    'setfont': ('bb', 'c_bb_setfont'), 'loadfont': ('bb', 'c_bb_setfont'),
    'fbset': ('bb', 'c_bb_fbset'), 'fbsplash': ('bb', 'c_bb_fbsplash'),
    'resize': ('bb', 'c_bb_resize'), 'beep': ('bb', 'c_bb_beep'),
    'eject': ('bb', 'c_bb_eject'), 'devmem': ('bb', 'c_bb_devmem'),
    'run-init': ('bb', 'c_bb_run_init'),
    'expand': ('bb', 'c_bb_expand'), 'unexpand': ('bb', 'c_bb_expand'),
    'fold': ('bb', 'c_bb_expand'),
    'dos2unix': ('bb', 'c_bb_dos2unix'), 'unix2dos': ('bb', 'c_bb_dos2unix'),
    'uuencode': ('bb', 'c_bb_uuencode'), 'uudecode': ('bb', 'c_bb_uuencode'),
    'cryptpw': ('bb', 'c_bb_cryptpw'), 'mkpasswd': ('bb', 'c_bb_cryptpw'),
    'adduser': ('bb', 'c_bb_adduser'), 'addgroup': ('bb', 'c_bb_adduser'),
    'deluser': ('bb', 'c_bb_deluser'), 'delgroup': ('bb', 'c_bb_deluser'),
    'chpasswd': ('bb', 'c_bb_chpasswd'),
    'shuf': ('bb', 'c_bb_shuf'), 'shred': ('bb', 'c_bb_shred'),
    'readahead': ('bb', 'c_bb_readahead'),
    'ar': ('bb', 'c_bb_ar'), 'cpio': ('bb', 'c_bb_cpio'),
    'gzip': ('bb', 'c_bb_gzip'), 'gunzip': ('bb', 'c_bb_gzip'),
    'zcat': ('bb', 'c_bb_gzip'), 'bzip2': ('bb', 'c_bb_gzip'),
    'bunzip2': ('bb', 'c_bb_gzip'), 'bzcat': ('bb', 'c_bb_gzip'),
    'xz': ('bb', 'c_bb_gzip'), 'unxz': ('bb', 'c_bb_gzip'),
    'xzcat': ('bb', 'c_bb_gzip'), 'lzma': ('bb', 'c_bb_gzip'),
    'unlzma': ('bb', 'c_bb_gzip'), 'lzcat': ('bb', 'c_bb_gzip'),
    'lzop': ('bb', 'c_bb_gzip'), 'unlzop': ('bb', 'c_bb_gzip'),
    'lzopcat': ('bb', 'c_bb_gzip'),
    'findfs': ('bb', 'c_bb_findfs'),
    'halt': ('bb', 'c_bb_halt'), 'poweroff': ('bb', 'c_bb_halt'),
    'reboot': ('bb', 'c_bb_halt'),
    'init': ('bb', 'c_bb_partprobe'), 'login': ('bb', 'c_bb_partprobe'),
    'ftpget': ('bb', 'c_bb_wget'), 'ftpput': ('bb', 'c_bb_wget'),
    'switch_root': ('bb', 'c_switch_root'),
    'mdev': ('bb', 'c_mdev'), 'pivot_root': ('bb', 'c_pivot_root'),
    'chroot': ('bb', 'c_chroot'),
    'su': ('bb', 'c_su'),
}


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
    group = "root:x:0:\ndaemon:x:1:\nbin:x:2:\nsys:x:3:\nuser:x:1000:\n"
    hosts = "127.0.0.1\tlocalhost\n127.0.1.1\tPyLinux\n::1\t\tlocalhost ip6-localhost ip6-loopback\n"
    os_release = (
        'NAME="PyLinux"\n'
        'VERSION="正式版 v1_26_10_18"\n'
        'ID=pylinux\n'
        'ID_LIKE=debian\n'
        'PRETTY_NAME="PyLinux v1_26_10_18"\n'
        'VERSION_ID="1_26_10_18"\n'
        'HOME_URL="https://www.pylinux.org/"\n'
        'VERSION_CODENAME=formal\n'
    )
    main_py = ("#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\n\n"
               "def main():\n    print('Hello, world!')\n\n"
               "if __name__ == '__main__':\n    main()\n")
    readme = ("# Demo Project\n\nA tiny sample project created by pylinux.\n\n"
              "## Build\n\n    make\n\n## Run\n\n    python3 main.py\n")
    makefile = (".PHONY: all clean\n\nall:\n\t@echo \"building demo...\"\n\t"
                "@python3 -c \"print('ok')\"\n\nclean:\n\t@rm -f *.pyc\n\t@echo \"cleaned\"\n")
    bashrc = ("# ~/.bashrc\nexport PS1='\\u@\\h:\\w\\$ '\n"
              "alias ll='ls -alF'\nalias la='ls -A'\nalias l='ls -CF'\n"
              "alias grep='grep --color=auto'\n")
    rootrc = ("# ~/.bashrc (root)\nexport PS1='\\u@\\h:\\w\\# '\n"
              "alias ll='ls -alF'\n")
    syslog = "".join(
        f"{time.strftime('%b %d %H:%M:%S', time.localtime(time.time() - i * 600))} "
        f"PyLinux systemd[1]: Started Session {1000 + i} of user user.\n"
        for i in range(20, 0, -1))

    root = d('',
        d('bin',
            f('ls', 'ELF binary'), f('cat', 'ELF binary'), f('grep', 'ELF binary'),
            f('bash', 'ELF binary'), f('sh', 'ELF binary'), f('cp', 'ELF binary'),
            f('mv', 'ELF binary'), f('rm', 'ELF binary'), f('echo', 'ELF binary'),
            f('busybox', 'ELF binary'),
            l('ash', 'busybox'), l('dash', 'busybox'),
            l('chmod', 'busybox'), l('chown', 'busybox'), l('ln', 'busybox'),
            l('mkdir', 'busybox'), l('mknod', 'busybox'), l('mktemp', 'busybox'),
            l('mount', 'busybox'), l('rmdir', 'busybox'), l('sed', 'busybox'),
            l('sleep', 'busybox'), l('stat', 'busybox'), l('touch', 'busybox'),
            l('umount', 'busybox'), l('uname', 'busybox'),
        ),
        d('boot',
            f('grub.cfg', 'set timeout=5\n'),
            f('vmlinuz-5.15.0-91-generic', 'ELF binary'),
            f('initrd.img-5.15.0-91-generic', 'gzip compressed data'),
            f('config-5.15.0-91-generic', 'CONFIG_X86_64=y\n'),
            d('grub', f('grub.cfg',
                'menuentry "PyLinux" {\n'
                '    linux /boot/vmlinuz-5.15.0-91-generic root=UUID=abcd-1234 ro quiet splash\n'
                '    initrd /boot/initrd.img-5.15.0-91-generic\n}\n')),
        ),
        d('dev',
            f('null', ''), f('zero', ''), f('tty', ''), f('random', ''),
            f('urandom', ''), f('sda', ''), f('sda1', ''), f('console', ''),
            f('ptmx', ''), f('stdin', ''), f('stdout', ''), f('stderr', ''),
        ),
        d('etc',
            f('passwd', passwd), f('group', group), f('hosts', hosts),
            f('hostname', 'PyLinux\n'), f('os-release', os_release),
            f('fstab', 'UUID=abcd-1234 / ext4 defaults 0 1\n'),
            f('resolv.conf', 'nameserver 8.8.8.8\nnameserver 1.1.1.1\n'),
            f('shadow', 'root:$6$xyz:19000:0:99999:7:::\nuser:$6$abc:19000:0:99999:7:::\n'),
            f('issue', 'PyLinux v1_26_10_18 \\n \\l\n'),
            f('shells', '/bin/sh\n/bin/bash\n/bin/dash\n/bin/ash\n'),
            d('apt', f('sources.list', 'deb http://archive.pylinux.org/pylinux formal main\n')),
            d('ssh', f('sshd_config', 'Port 22\nPermitRootLogin no\n')),
            d('nginx', f('nginx.conf', 'worker_processes auto;\n')),
            d('init.d', f('ssh', '#!/bin/sh\n'), f('nginx', '#!/bin/sh\n'), f('cron', '#!/bin/sh\n')),
            d('default'),
            d('systemd', f('system.conf', '[Manager]\nLogLevel=info\n')),
        ),
        d('home',
            d(home,
                f('.bashrc', bashrc),
                f('.bash_history', 'ls -la\ncd projects\ngit status\n'),
                f('.profile', '# ~/.profile\n'),
                d('Desktop'), d('Documents'), d('Downloads'),
                d('Music'), d('Pictures'), d('Videos'),
                f('hello.txt', 'Hello, Linux!\nWelcome to PyLinux v1_26_10_18.\n'),
                f('notes.md', '# Notes\n\n- learn shell\n- write code\n- have fun\n'),
                d('projects', d('demo',
                    f('main.py', main_py),
                    f('README.md', readme),
                    f('Makefile', makefile),
                    d('src', f('utils.py', 'def add(a, b):\n    return a + b\n')),
                    d('tests', f('test_utils.py', 'from src.utils import add\n')),
                )),
                perm='755', owner=home, group=home),
        ),
        d('lib',
            f('libc.so.6', 'ELF shared object'),
            l('libc.so', 'libc.so.6'),
            d('modules', d('5.15.0-91-generic', f('modules.dep', ''))),
        ),
        d('lib64', l('ld-linux-x86-64.so.2', '../lib/x86_64-linux-gnu/ld-linux-x86-64.so.2')),
        d('media'), d('mnt'), d('opt'),
        d('proc',
            f('version', 'Linux version 5.15.0-91-generic (buildd@pylinux) (gcc 11.4.0) #101-PyLinux SMP\n'),
            f('cpuinfo', 'processor\t: 0\nvendor_id\t: GenuineIntel\n'
                         'model name\t: Intel(R) Core(TM) i7-8700 CPU @ 3.20GHz\ncpu MHz\t\t: 3192.000\n'),
            f('meminfo', 'MemTotal:        8085420 kB\nMemFree:         3354620 kB\n'
                         'MemAvailable:    5242880 kB\n'),
            f('uptime', '12345.67 9876.54\n'),
            f('cmdline', 'BOOT_IMAGE=/boot/vmlinuz-5.15.0-91-generic '
                         'root=UUID=abcd-1234 ro quiet splash\n'),
            f('mounts', 'sysfs /sys sysfs rw 0 0\nproc /proc proc rw 0 0\n'),
        ),
        d('root',
            f('.bashrc', rootrc),
            f('.profile', '# ~/.profile (root)\n'),
            f('README', 'This is the root home directory.\n'),
            perm='700'),
        d('run'),
        d('sbin',
            f('init', 'ELF binary'), f('iptables', 'ELF binary'),
            f('fsck', 'ELF binary'), f('swapon', 'ELF binary'),
            f('init.sh', '#!/bin/sh\n')),
        d('srv'), d('sys'),
        d('tmp', perm='1777'),
        d('usr',
            d('bin',
                f('python3', 'ELF binary'), f('vim', 'ELF binary'),
                f('git', 'ELF binary'), f('curl', 'ELF binary'),
                f('ssh', 'ELF binary'), f('tree', 'ELF binary'),
                f('nano', 'ELF binary'), f('top', 'ELF binary'),
                f('apt', 'ELF binary'), f('apt-get', 'ELF binary'),
                f('systemctl', 'ELF binary'), f('dpkg', 'ELF binary'),
                f('env', 'ELF binary'), f('sudo', 'ELF binary'),
                f('su', 'ELF binary')),
            d('lib'), d('local', d('bin')), d('share', d('doc')),
        ),
        d('var',
            d('log',
                f('syslog', syslog),
                f('dpkg.log', '2026-10-18 10:00:00 install base-files:amd64 1.0pylinux\n'),
                f('auth.log', ''), f('kern.log', ''), f('dmesg', '')),
            d('lib', d('dpkg')),
            d('tmp'), d('www'),
            d('cache', d('apt', d('archives', d('partial')))),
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
    try: n = float(n)
    except Exception: return str(n)
    for unit in ['', 'K', 'M', 'G', 'T', 'P']:
        if abs(n) < 1024.0:
            return str(int(n)) if unit == '' else f"{n:.1f}{unit}"
        n /= 1024.0
    return f"{n:.1f}E"

def fake_ip(host):
    h = 0
    for ch in host: h = (h * 131 + ord(ch)) & 0xffffffff
    return f"{10 + h % 200}.{(h >> 8) % 256}.{(h >> 16) % 256}.{h % 254 + 1}"


# ============================================================
#  启动序列(BIOS → GRUB → Kernel → initramfs → systemd → 清屏 → MOTD)
# ============================================================
class BootSequence:
    def __init__(self, delay=0.006):
        self.delay = delay

    def _p(self, s='', delay=None):
        sys.stdout.write(s + '\n')
        sys.stdout.flush()
        dl = delay if delay is not None else self.delay
        if dl > 0:
            time.sleep(dl)

    def bios(self):
        w = C.WHT
        self._p(f"{w}SeaBIOS (version 1.16.0-debian-1.16.0-4){C.R}", 0.05)
        self._p("BUILD: gcc: (Debian 10.2.1-6) 10.2.1 20210110")
        self._p("")
        self._p("iPXE (http://ipxe.org) 01:03.0 CA00 PCI2.10 PnP PMM+7EFC8F90+7EF08F90 CA00")
        self._p("")
        self._p("iPXE (PCI 00:03.0) starting execution...ok")
        self._p("iPXE initialising devices...ok")
        self._p("")
        self._p("iPXE 1.21.1+ (gcc 9.3.0) 4.13.0-rc1 2021-01-20")
        self._p("")
        self._p("Booting from Hard Disk...", 0.1)
        self._p("")

    def grub(self):
        w = C.WHT
        self._p(f"{w}GRUB loading...{C.R}", 0.05)
        self._p("Welcome to GRUB!")
        self._p("")
        menu = (
            "                             GNU GRUB  version 2.06\n"
            "\n"
            "  ┌─────────────────────────────────────────────────────────────┐\n"
            "  │ *PyLinux v1_26_10_18                                        │\n"
            "  │  Advanced options for PyLinux                               │\n"
            "  │  Memory test (memtest86+)                                   │\n"
            "  │  Memory test (memtest86+, serial console 115200)            │\n"
            "  │                                                             │\n"
            "  └─────────────────────────────────────────────────────────────┘\n"
            "\n"
            "     Use the ↑ and ↓ keys to select which entry is highlighted.\n"
            "     Press enter to boot the selected OS, `e' to edit the commands\n"
            "     before booting or `c' for a command-line.\n"
            "\n"
            "     The highlighted entry will be executed automatically in 0s.\n"
        )
        self._p(menu, 0.15)
        self._p("")

    def kernel(self):
        msgs = [
            (0.000000, "Linux version 5.15.0-91-generic (buildd@pylinux) (gcc (PyLinux 11.4.0-1) 11.4.0, GNU ld (GNU Binutils for PyLinux) 2.38) #101-PyLinux SMP Tue Oct 18 08:00:00 UTC 2026"),
            (0.000000, "Command line: BOOT_IMAGE=/boot/vmlinuz-5.15.0-91-generic root=UUID=abcd-1234 ro quiet splash vt.handoff=7"),
            (0.000000, "KERNEL supported cpus:"),
            (0.000000, "  Intel GenuineIntel"),
            (0.000000, "  AMD AuthenticAMD"),
            (0.000000, "  Hygon HygonGenuine"),
            (0.000000, "  Centaur CentaurHauls"),
            (0.000000, "  zhaoxin   Shanghai"),
            (0.000000, "x86/fpu: Supporting XSAVE feature 0x001: 'x87 floating point registers'"),
            (0.000000, "x86/fpu: Supporting XSAVE feature 0x002: 'SSE registers'"),
            (0.000000, "x86/fpu: Supporting XSAVE feature 0x004: 'AVX registers'"),
            (0.000000, "x86/fpu: xstate_offset[2]:  576, xstate_sizes[2]:  256"),
            (0.000000, "x86/fpu: Enabled xstate features 0x7, context size is 832 bytes, using 'compacted' format."),
            (0.000000, "BIOS-provided physical RAM map:"),
            (0.000000, "BIOS-e820: [mem 0x0000000000000000-0x000000000009fbff] usable"),
            (0.000000, "BIOS-e820: [mem 0x000000000009fc00-0x000000000009ffff] reserved"),
            (0.000000, "BIOS-e820: [mem 0x00000000000f0000-0x00000000000fffff] reserved"),
            (0.000000, "BIOS-e820: [mem 0x0000000000100000-0x000000007ffdffff] usable"),
            (0.000000, "BIOS-e820: [mem 0x00000000feffc000-0x00000000feffffff] reserved"),
            (0.000000, "BIOS-e820: [mem 0x00000000fffc0000-0x00000000ffffffff] reserved"),
            (0.000000, "NX (Execute Disable) protection: active"),
            (0.000000, "SMBIOS 2.8 present."),
            (0.000000, "DMI: QEMU Standard PC (i440FX + PIIX, 1996), BIOS 1.16.0-debian-1.16.0-4 04/01/2014"),
            (0.000000, "tsc: Detected 3192.000 MHz processor"),
            (0.000000, "e820: update [mem 0x00000000-0x00000fff] usable ==> reserved"),
            (0.000000, "last_pfn = 0x7ffe0 max_arch_pfn = 0x400000000"),
            (0.000000, "x86/PAT: Configuration [0-7]: WB  WC  UC- UC  WB  WP  UC- WT"),
            (0.000000, "Memory: 7895236K/8388608K available (16393K kernel code, 3396K rwdata, 10404K rodata, 2692K init, 5776K bss, 232284K reserved, 0K cma-reserved)"),
            (0.000000, "SLUB: HWalign=64, Order=0-3, MinObjects=0, CPUs=1, Nodes=1"),
            (0.000000, "Kernel/User page tables isolation: enabled"),
            (0.000000, "rcu: Hierarchical RCU implementation."),
            (0.000000, "NR_IRQS: 4352, nr_irqs: 4352, preallocated irqs: 16"),
            (0.000001, "clocksource: tsc-early: mask: 0xffffffffffffffff max_cycles: 0x2e03c9b1c1c, max_idle_ns: 440795271516 ns"),
            (0.000001, "Calibrating delay loop (skipped), value calculated using timer frequency.. 6384.00 BogoMIPS (lpj=12768000)"),
            (0.000005, "Mount-cache hash table entries: 16384 (order: 5, 131072 bytes, linear)"),
            (0.000010, "ACPI: Core revision 20210730"),
            (0.001000, "ACPI: Added _OSI(Module Device)"),
            (0.001001, "ACPI: Added _OSI(Processor Device)"),
            (0.001002, "ACPI: Added _OSI(3.0 _SCP Extensions)"),
            (0.001500, "smpboot: Allowing 1 CPUs, 0 hotplug CPUs"),
            (0.002000, "PM: Registered nosave memory: [mem 0x0009f000-0x0009ffff]"),
            (0.002500, "PM: Registered nosave memory: [mem 0x000f0000-0x000fffff]"),
            (0.003000, "Zone ranges:"),
            (0.003001, "  DMA      [mem 0x0000000000001000-0x0000000000ffffff]"),
            (0.003002, "  DMA32    [mem 0x0000000001000000-0x00000000ffffffff]"),
            (0.004000, "percpu: Embedded 60.81 tons of pages"),
            (0.004500, "Built 1 zonelists, mobility grouping on.  Total pages: 2067167"),
            (0.005000, "Policy zone: DMA32"),
            (0.006000, "Kernel command line: BOOT_IMAGE=/boot/vmlinuz-5.15.0-91-generic root=UUID=abcd-1234 ro quiet splash vt.handoff=7"),
            (0.007000, "Unknown kernel command line parameters \"splash\", will be passed to user space."),
            (0.008000, "Dentry cache hash table entries: 1048576 (order: 11, 8388608 bytes, linear)"),
            (0.008500, "Inode-cache hash table entries: 524288 (order: 10, 4194304 bytes, linear)"),
            (0.009000, "mem auto-init: stack:off, heap alloc:on, heap free:off"),
            (0.010000, "Memory: 7726944K/8388608K available (16393K kernel code, 3396K rwdata, 10404K rodata, 2692K init, 5776K bss, 661408K reserved, 0K cma-reserved)"),
            (0.011000, "SLUB: HWalign=64, Order=0-3, MinObjects=0, CPUs=1, Nodes=1"),
            (0.012000, "rcu: Preemptible hierarchical RCU implementation."),
            (0.013000, "rcu: RCU calculated value of scheduler-enlistment delay is 10 jiffies."),
            (0.013500, "NR_IRQS: 4352, nr_irqs: 4352, preallocated irqs: 16"),
            (0.014000, "clocksource: tsc: mask: 0xffffffffffffffff max_cycles: 0x2e03c9b1c1c, max_idle_ns: 440795271516 ns"),
            (0.015000, "ACPI: Early table checksum verification disabled"),
            (0.015001, "ACPI: RSDP 0x00000000000F5A20 00024 (v02 BOCHS )"),
            (0.015002, "ACPI: RSDT 0x000000007FFE1B30 00034 (v01 BOCHS  BXPCRSDT 00000001 BXPC 00000001)"),
            (0.015003, "ACPI: FACP 0x000000007FFF4E00 00074 (v01 BOCHS  BXPCFACP 00000001 BXPC 00000001)"),
            (0.015500, "ACPI: DSDT 0x000000007FFE1C20 012C1 (v01 BOCHS  BXPCDSDT 00000001 BXPC 00000001)"),
            (0.020000, "ACPI: 1 ACPI AML tables successfully acquired and loaded"),
            (0.021000, "ACPI: [Firmware Bug]: BIOS _OSI(Linux) query ignored"),
            (0.022000, "ACPI: Interpreter enabled"),
            (0.023000, "ACPI: PM: (supports S0 S3 S4 S5)"),
            (0.024000, "ACPI: Using IOAPIC for interrupt routing"),
            (0.025000, "PCI: Using configuration type 1 for base access"),
            (0.030000, "ACPI: PCI Root Bridge [PCI0] (domain 0000 [bus 00-ff])"),
            (0.031000, "pci_bus 0000:00: root bus resource [io  0x0cf8-0x0cff]"),
            (0.032000, "pci_bus 0000:00: root bus resource [io  0x0d00-0xffff]"),
            (0.033000, "pci_bus 0000:00: root bus resource [mem 0x000a0000-0x000bffff]"),
            (0.034000, "pci_bus 0000:00: root bus resource [mem 0x80000000-0xfebfffff]"),
            (0.035000, "pci 0000:00:00.0: [8086:1237] type 00 class 0x060000"),
            (0.036000, "pci 0000:00:01.0: [8086:7000] type 00 class 0x060100"),
            (0.037000, "pci 0000:00:01.1: [8086:7010] type 00 class 0x010180"),
            (0.038000, "pci 0000:00:01.3: [8086:7113] type 00 class 0x068000"),
            (0.040000, "pci 0000:00:02.0: [1234:1111] type 00 class 0x030000"),
            (0.041000, "pci 0000:00:03.0: [8086:100e] type 00 class 0x020000"),
            (0.042000, "pci 0000:00:04.0: [8086:2668] type 00 class 0x040300"),
            (0.050000, "pci 0000:00:1f.0: [8086:7000] type 00 class 0x060100"),
            (0.051000, "pci 0000:00:1f.2: [8086:2829] type 00 class 0x010601"),
            (0.060000, "usb usb1: New USB device found, idVendor=1d6b, idProduct=0001"),
            (0.061000, "usb usb1: Product: UHCI Host Controller"),
            (0.062000, "usb usb1: Manufacturer: Linux 5.15.0-91-generic uhci_hcd"),
            (0.063000, "usb usb1: SerialNumber: 0000:00:01.2"),
            (0.070000, "hub 1-0:1.0: USB hub found"),
            (0.071000, "hub 1-0:1.0: 2 ports detected"),
            (0.080000, "EXT4-fs (sda1): mounted filesystem with ordered data mode. Opts: (null). Quota mode: none."),
            (0.081000, "VFS: Mounted root (ext4 filesystem) readonly on device 8:1."),
            (0.100000, "Freeing unused kernel image (initmem) memory: 2692K"),
            (0.101000, "Write protecting the kernel read-only data: 26624k"),
            (0.102000, "Freeing unused kernel image (text/rodata gap) memory: 2032K"),
            (0.103000, "Freeing unused kernel image (rodata/data gap) memory: 1408K"),
            (0.104000, "Run /init as init process"),
            (0.105000, "  with arguments:"),
            (0.105001, "    /init"),
            (0.105002, "  with environment:"),
            (0.105003, "    HOME=/"),
            (0.105004, "    TERM=linux"),
            (0.105005, "    BOOT_IMAGE=/boot/vmlinuz-5.15.0-91-generic"),
        ]
        for ts, msg in msgs:
            self._p(f"[{ts:12.6f}] {msg}", 0.002)
        self._p("")

    def initramfs(self):
        self._p("[    0.200000] systemd[1]: systemd 249.11-pylinux1 running in system mode "
                "(+PAM +AUDIT +SELINUX +APPARMOR +IMA +SMACK +SECCOMP +GCRYPT +GNUTLS "
                "+OPENSSL +ACL +BLKID +CURL +ELFUTILS +FIDO2 +IDN2 -IDN +IPTC +KMOD "
                "+LIBCRYPTSETUP +LIBFDISK +PCRE2 -PWQUALITY -P11KIT -QRENCODE +TPM2 "
                "+BZIP2 +LZ4 +XZ +ZLIB +ZSTD -XKBCOMMON +UTMP +SYSVINIT default-hierarchy=unified", 0.01)
        self._p("")
        self._p("BusyBox v1.30.1 (PyLinux 1:1.30.1-1) multi-call binary.", 0.03)
        self._p("BusyBox is copyrighted by many authors between 1998-2015.")
        self._p("Licensed under GPLv2. See source distribution for detailed")
        self._p("copyright notices.")
        self._p("")
        self._p("Usage: busybox [function [arguments]...]")
        self._p("   or: busybox --list[-full]")
        self._p("   or: busybox --show SCRIPT")
        self._p("   or: busybox --install [-s] [DIR]")
        self._p("   or: function [arguments]...")
        self._p("")
        self._p("\tBusyBox is a multi-call binary that combines many common Unix")
        self._p("\tutilities into a single executable.  Most people will create a")
        self._p("\tlink to busybox for each function they wish to use and BusyBox")
        self._p("\twill act like whatever it was invoked as.")
        self._p("")
        self._p("Currently defined functions:")
        line = "  "
        for app in BUSYBOX_APPLETS:
            if len(line) + len(app) + 2 > 78:
                self._p(line.rstrip(', '))
                line = "  "
            line += app + ", "
        if line.strip():
            self._p(line.rstrip(', '))
        self._p("")
        self._p("Loading, please wait...", 0.05)
        self._p("Starting version 249.11-pylinux1")
        self._p("")
        self._p("/dev/sda1: recovering journal", 0.03)
        self._p("/dev/sda1: clean, 234567/3276800 files, 1234567/13107200 blocks")
        self._p("")
        self._p("Begin: Loading essential drivers ... done.")
        self._p("Begin: Running /scripts/init-premount ... done.")
        self._p("Begin: Mounting root file system ... Begin: Running /scripts/local-top ... done.")
        self._p("Begin: Running /scripts/local-premount ... done.")
        self._p("Begin: Will now check root file system ... fsck from util-linux 2.37.2")
        self._p("[/sbin/fsck.ext4 (1) -- /dev/sda1] fsck.ext4 -a -C0 /dev/sda1 ")
        self._p("/dev/sda1: clean, 234567/3276800 files, 1234567/13107200 blocks")
        self._p("done.")
        self._p("Begin: Running /scripts/local-bottom ... done.")
        self._p("Begin: Running /scripts/init-bottom ... done.")
        self._p("")
        self._p("[    2.500000] systemd[1]: Detected architecture x86-64.")
        self._p("[    2.510000] systemd[1]: Hostname set to <PyLinux>.")
        self._p("")

    def systemd_boot(self):
        ok = f"{C.GRN}  OK  {C.R}"
        items = [
            "Set console font and keymap",
            "Create list of static device nodes for the current kernel",
            "Load Kernel Modules",
            "Apply Kernel Variables",
            "Mount Kernel Debug File System",
            "Mount POSIX Message Queue File System",
            "Create Static Device Nodes in /dev",
            "Create System Users",
            "Create Static Device Nodes in /dev",
            "Rule-based Manager for Device Events and Files",
            "Set console font and keymap",
            "Journal Service",
            "Flush Journal to Persistent Storage",
            "Load/Save Random Seed",
            "Apply Kernel Variables",
            "Network Configuration",
            "Network Name Resolution",
            "Login Service",
            "User Login Management",
            "Permit User Sessions",
            "OpenBSD Secure Shell server",
            "A high performance web server",
            "Regular background program processing daemon",
            "Daily apt download activities",
            "Daily apt upgrade and clean activities",
            "Update UTMP about System Boot/Shutdown",
            "Message of the Day",
        ]
        for name in items:
            pad = "." * max(1, 62 - len(name))
            self._p(f"[{ok}] {name} {C.DIM}{pad}{C.R}", 0.01)
        self._p("")
        self._p("[    5.100000] systemd[1]: Reached target Multi-User System.")
        self._p("[    5.101000] systemd[1]: Reached target Graphical Interface.")
        self._p("[    5.102000] systemd[1]: Startup finished in 3.456s (kernel) + 2.345s (userspace) = 5.801s.")
        self._p("")

    def motd(self):
        banner = f"""{C.BCYN}Welcome to PyLinux v1_26_10_18 (GNU/Linux 5.15.0-91-generic x86_64){C.R}

 * Documentation:  https://docs.pylinux.org
 * Management:     https://console.pylinux.org
 * Support:        https://pylinux.org/support

  System information as of {time.strftime('%a %b %d %H:%M:%S %Z %Y')}

  System load:  0.08               Processes:             128
  Usage of /:   38.0% of 49.98GB   Users logged in:       1
  Memory usage: 27%                IPv4 address for eth0: 192.168.1.100
  Swap usage:   0%

0 updates can be applied immediately.


{C.DIM}这是 PyLinux 一个由 Python 实现的 仿 Linux
输入 {C.R}{C.YEL}help{C.R}{C.DIM} 查看内置命令，{C.R}{C.YEL}plv{C.R}{C.DIM} 查看版本，{C.R}{C.YEL}exit{C.R}{C.DIM} 退出。{C.R}
"""
        sys.stdout.write(banner)
        sys.stdout.flush()

    def run(self):
        self.bios()
        self.grub()
        self.kernel()
        self.initramfs()
        self.systemd_boot()
        # 清屏(只保留 MOTD + 提示符)
        sys.stdout.write('\033[2J\033[H')
        sys.stdout.flush()
        self.motd()


# ============================================================
#  Shell
# ============================================================
class Shell:
    def __init__(self):
        self.fs = build_fs()
        self.cwd = '/home/user'
        self.user = 'user'
        self.host = 'PyLinux'
        self.env = {
            'PATH': '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin',
            'HOME': '/home/user', 'USER': 'user', 'LOGNAME': 'user',
            'SHELL': '/bin/bash', 'PWD': '/home/user', 'OLDPWD': '/home/user',
            'LANG': 'en_US.UTF-8', 'TERM': 'xterm-256color', 'HOSTNAME': 'PyLinux',
            'EDITOR': 'vim', 'HISTSIZE': '1000',
        }
        self.history = []
        self.aliases = {}
        self.ret = 0
        self.running = True
        self.start_time = time.time()
        self.commands = self._build_commands()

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
            'alias': self.c_alias, 'unalias': self.c_unalias, 'set': self.c_set,
            'head': self.c_head, 'tail': self.c_tail, 'wc': self.c_wc,
            'grep': self.c_grep, 'find': self.c_find, 'tree': self.c_tree,
            'stat': self.c_stat, 'file': self.c_file,
            'chmod': self.c_chmod, 'chown': self.c_chown,
            'id': self.c_id, 'groups': self.c_groups,
            'seq': self.c_seq, 'sleep': self.c_sleep,
            'true': self.c_true, 'false': self.c_false,
            'sort': self.c_sort, 'uniq': self.c_uniq, 'rev': self.c_rev,
            'tac': self.c_tac, 'nl': self.c_nl, 'cut': self.c_cut, 'tr': self.c_tr,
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
            'umask': self.c_umask,
            'busybox': self.c_busybox,
            'plv': self.c_plv,
        }

    # ---------- plv (PyLinuxVersion) ----------
    def c_plv(self, args, s):
        if args and args[0] in ('-s', '--short'):
            return 'PyLinux 正式版 v1_26_10_18\n', '', 0
        if args and args[0] in ('-v', '--version'):
            return 'plv (PyLinuxVersion) 正式版 v1_26_10_18\n', '', 0

        logo = (
            f"{C.CYN}  ____        _     _                 {C.R}\n"
            f"{C.CYN} |  _ \\ _   _| |   (_)_ __  _   ___  __{C.R}\n"
            f"{C.CYN} | |_) | | | | |   | | '_ \\| | | \\ \\/ /{C.R}\n"
            f"{C.CYN} |  __/| |_| | |___| | | | | |_| |>  < {C.R}\n"
            f"{C.CYN} |_|    \\__, |_____|_|_| |_|\\__,_/_/\\_\\{C.R}\n"
            f"{C.CYN}        |___/                         {C.R}\n"
        )
        up = int(time.time() - self.start_time) + 12345
        h, rem = divmod(up, 3600); m = rem // 60
        rows = [
            ("OS",        "PyLinux 正式版 v1_26_10_18"),
            ("Kernel",    "5.15.0-91-generic"),
            ("Build",     "#101-PyLinux SMP Tue Oct 18 08:00:00 UTC 2026"),
            ("Arch",      "x86_64"),
            ("Host",      self.host),
            ("User",      self.user),
            ("Shell",     "/bin/bash"),
            ("Uptime",    f"{h} hours, {m} mins"),
            ("Python",    sys.version.split()[0]),
            ("Homepage",  "https://www.pylinux.org/"),
        ]
        info = [f"{C.BGRN}{self.user}@{self.host}{C.R}",
                f"{C.DIM}─────────────────────────────────────{C.R}"]
        for k, v in rows:
            info.append(f"  {C.B}{k:<9}{C.R} {v}")
        return logo + "\n" + "\n".join(info) + "\n", '', 0

    # ---------- BusyBox ----------
    def c_busybox(self, args, stdin):
        if not args:
            lines = [
                "BusyBox v1.30.1 (PyLinux 1:1.30.1-1) multi-call binary.",
                "BusyBox is copyrighted by many authors between 1998-2015.",
                "Licensed under GPLv2. See source distribution for detailed",
                "copyright notices.", "",
                "Usage: busybox [function [arguments]...]",
                "   or: busybox --list[-full]",
                "   or: busybox --show SCRIPT",
                "   or: busybox --install [-s] [DIR]",
                "   or: function [arguments]...", "",
                "\tBusyBox is a multi-call binary that combines many common Unix",
                "\tutilities into a single executable.  Most people will create a",
                "\tlink to busybox for each function they wish to use and BusyBox",
                "\twill act like whatever it was invoked as.", "",
                "Currently defined functions:",
            ]
            line = "  "
            for app in BUSYBOX_APPLETS:
                if len(line) + len(app) + 2 > 78:
                    lines.append(line.rstrip(', '))
                    line = "  "
                line += app + ", "
            if line.strip():
                lines.append(line.rstrip(', '))
            return '\n'.join(lines) + '\n', '', 0

        if args[0] == '--list':
            return '\n'.join(BUSYBOX_APPLETS) + '\n', '', 0
        if args[0] == '--list-full':
            return '\n'.join('/usr/bin/' + a for a in BUSYBOX_APPLETS) + '\n', '', 0
        if args[0] in ('--install', '--show'):
            return '', '', 0

        applet, rest = args[0], args[1:]
        target = BUSYBOX_DISPATCH.get(applet)
        if target:
            kind, name = target
            if kind == 'cmd':
                fn = self.commands.get(name)
                if fn: return fn(rest, stdin)
            elif kind == 'deco':
                fn = DECORATIVE.get(name)
                if fn: return fn(self, rest, stdin)
            elif kind == 'bb':
                fn = getattr(self, name, None)
                if fn: return fn(rest, stdin)
        if applet in self.commands:
            return self.commands[applet](rest, stdin)
        if applet in DECORATIVE:
            return DECORATIVE[applet](self, rest, stdin)
        return '', f"busybox: applet not found: {applet}\n", 127

    # ---------- 提示符 ----------
    def prompt(self):
        p = self.cwd
        home = self.env.get('HOME', '/home/user')
        if p == home: p = '~'
        elif p.startswith(home + '/'): p = '~' + p[len(home):]
        if self.user == 'root':
            return (f"\001{C.BRED}\002{self.user}@{self.host}\001{C.R}\002:"
                    f"\001{C.BBLU}\002{p}\001{C.R}\002# ")
        return (f"\001{C.BGRN}\002{self.user}@{self.host}\001{C.R}\002:"
                f"\001{C.BBLU}\002{p}\001{C.R}\002$ ")

    def run(self):
        self._setup_readline()
        while self.running:
            try:
                line = input(self.prompt())
            except EOFError:
                print('logout'); break
            except KeyboardInterrupt:
                print('^C'); continue
            if not line.strip(): continue
            self.history.append(line)
            try:
                self.run_line(line)
            except Exception as e:
                sys.stderr.write(f"{C.RED}shell: internal error: {e}{C.R}\n")
                self.ret = 1

    def _setup_readline(self):
        if readline is None: return
        cmds = list(self.commands.keys()) + list(DECORATIVE.keys()) + ['busybox']
        def completer(text, state):
            idx = readline.get_begidx()
            matches = ([c for c in cmds if c.startswith(text)] if idx == 0
                       else self._complete_path(text))
            try: return matches[state]
            except IndexError: return None
        readline.set_completer(completer)
        readline.set_completer_delims(' \t\n;|&<>')
        try: readline.parse_and_bind('tab: complete')
        except Exception: pass

    def _complete_path(self, text):
        dd = os.path.dirname(text) or '.'
        base = os.path.basename(text)
        node = self.get(dd)
        if node is None or node.kind != 'dir': return []
        res = []
        for k in sorted(node.children):
            if k.startswith(base):
                prefix = (dd + '/' if dd != '.' else '')
                r = prefix + k
                if node.children[k].kind == 'dir': r += '/'
                res.append(r)
        return res

    @staticmethod
    def tokenize(s):
        tokens, cur, i, n, in_q, op_prefix = [], '', 0, len(s), None, ''
        while i < n:
            ch = s[i]
            if in_q:
                if ch == in_q: in_q = None
                elif ch == '\\' and in_q == '"' and i + 1 < n:
                    i += 1; cur += s[i]
                else: cur += ch
                i += 1
            else:
                if ch in '"\'':
                    in_q = ch; i += 1
                elif ch == '\\' and i + 1 < n:
                    i += 1; cur += s[i]; i += 1
                elif ch in ' \t':
                    if cur: tokens.append(cur); cur = ''
                    i += 1
                elif ch in '|&;<>':
                    if cur:
                        if cur.isdigit() and ch in '<>': op_prefix = cur; cur = ''
                        else: tokens.append(cur); cur = ''
                    j = i
                    while j < n and s[j] in '|&;<>': j += 1
                    tokens.append(op_prefix + s[i:j]); op_prefix = ''; i = j
                else: cur += ch; i += 1
        if cur: tokens.append(cur)
        return tokens

    def expand_vars(self, s):
        s = s.replace('$?', str(self.ret)).replace('$$', str(os.getpid())).replace('$#', '0')
        return re.sub(r'\$\{(\w+)\}|\$(\w+)',
                      lambda m: self.env.get(m.group(1) or m.group(2), ''), s)

    def expand_arg(self, a):
        a = self.expand_vars(a)
        if a.startswith('~'): a = self.env.get('HOME', '/home/user') + a[1:]
        return a

    def glob_expand(self, pat):
        if not any(c in pat for c in '*?['): return [pat]
        dd = os.path.dirname(pat) or '.'
        base = os.path.basename(pat)
        node = self.get(dd)
        if node is None or node.kind != 'dir': return [pat]
        res = []
        for k in sorted(node.children):
            if k.startswith('.') and not base.startswith('.'): continue
            if fnmatch.fnmatchcase(k, base):
                res.append((dd + '/' + k) if dd != '.' else k)
        return res or [pat]

    def split_path(self, path):
        if not path: path = '.'
        path = self.expand_vars(path)
        if path.startswith('~'): path = self.env.get('HOME', '/home/user') + path[1:]
        if not path.startswith('/'):
            path = (self.cwd if self.cwd != '/' else '') + '/' + path
        parts = []
        for p in path.split('/'):
            if p in ('', '.'): continue
            if p == '..':
                if parts: parts.pop()
            else: parts.append(p)
        return parts

    def get(self, path, _depth=0):
        if _depth > 20: return None
        node = self.fs
        for p in self.split_path(path):
            if node.kind != 'dir': return None
            nxt = node.children.get(p)
            if nxt is None: return None
            if nxt.kind == 'link':
                nxt = self.get(nxt.content, _depth + 1)
                if nxt is None: return None
            node = nxt
        return node

    def abspath(self, path): return '/' + '/'.join(self.split_path(path))

    def parent_node(self, path):
        parts = self.split_path(path)
        if not parts: return None, None
        name = parts[-1]
        node = self.fs
        for p in parts[:-1]:
            nxt = node.children.get(p)
            if nxt is None or nxt.kind != 'dir': return None, None
            node = nxt
        return node, name

    def read_file(self, path):
        n = self.get(path)
        return None if n is None or n.kind != 'file' else n.content

    def write_file(self, path, content, append=False):
        n = self.get(path)
        if n is not None and n.kind == 'file':
            n.content = (n.content if append else '') + content
            n.mtime = time.time()
            return True
        parent, name = self.parent_node(path)
        if parent is None: return False
        parent.children[name] = Node(name, 'file', content=content,
                                     owner=self.user, group=self.user)
        return True

    def node_size(self, node):
        return 4096 if node.kind == 'dir' else len(node.content.encode('utf-8', 'ignore'))

    def perm_str(self, node):
        p = node.perm.ljust(3, '0')
        s = 'd' if node.kind == 'dir' else ('l' if node.kind == 'link' else '-')
        for i, ch in enumerate('rwxrwxrwx'):
            try: bit = int(p[i // 3])
            except Exception: bit = 0
            s += ch if (bit >> (2 - i % 3)) & 1 else '-'
        return s

    def colorize_name(self, node, name):
        if node.kind == 'dir': return f"{C.BBLU}{C.B}{name}{C.R}"
        if node.kind == 'link': return f"{C.BCYN}{name}{C.R}"
        if name.endswith(('.zip', '.tar', '.gz', '.bz2', '.xz', '.7z', '.rar')):
            return f"{C.RED}{name}{C.R}"
        if name.endswith(('.py', '.sh', '.c', '.cpp', '.h', '.js', '.rb', '.go', '.rs', '.java')):
            return f"{C.GRN}{name}{C.R}"
        if name.endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.mp3', '.mp4', '.avi')):
            return f"{C.MAG}{name}{C.R}"
        if name.startswith('.'): return f"{C.CYN}{name}{C.R}"
        return name

    def long_format(self, node, name):
        perm = self.perm_str(node)
        nlink = 2 if node.kind == 'dir' else 1
        size = self.node_size(node)
        mt = time.strftime('%b %d %H:%M', time.localtime(node.mtime))
        s = f"{perm} {nlink:>2} {node.owner:<8} {node.group:<8} {size:>8} {mt} "
        s += self.colorize_name(node, name)
        if node.kind == 'link': s += f" -> {node.content}"
        return s

    def run_line(self, line):
        line = line.strip()
        if not line or line.startswith('#'): return
        tokens = self.tokenize(line)
        if not tokens: return
        if tokens[0] in self.aliases:
            tokens = self.tokenize(self.aliases[tokens[0]]) + tokens[1:]
        while tokens and re.match(r'^[A-Za-z_]\w*=', tokens[0]):
            k, _, v = tokens[0].partition('=')
            self.env[k] = self.expand_vars(v)
            tokens = tokens[1:]
        if not tokens: return
        groups, cur, sep = [], [], None
        for t in tokens:
            if t in (';', '&&', '||'):
                groups.append((sep, cur)); cur = []; sep = t
            else: cur.append(t)
        groups.append((sep, cur))
        for sep, seg in groups:
            if not seg: continue
            if sep == '&&' and self.ret != 0: continue
            if sep == '||' and self.ret == 0: continue
            self.run_pipeline(seg)

    def run_pipeline(self, tokens):
        segs, cur = [], []
        for t in tokens:
            if t == '|': segs.append(cur); cur = []
            else: cur.append(t)
        segs.append(cur)
        stdin_data = ''
        for seg in segs:
            argv, redir = self.parse_redirect(seg)
            if not argv: continue
            new_argv = []
            for i, a in enumerate(argv):
                a = self.expand_arg(a)
                if i > 0 and a.startswith('-'): new_argv.append(a)
                else: new_argv.extend(self.glob_expand(a))
            argv = new_argv
            if redir['in']:
                data = self.read_file(redir['in'])
                if data is None:
                    sys.stderr.write(f"bash: {redir['in']}: No such file or directory\n")
                    self.ret = 1; return
                stdin_data = data
            try: out, err, rc = self.execute(argv, stdin_data)
            except Exception as e: out, err, rc = '', f"{argv[0]}: {e}\n", 1
            if redir['out']:
                self.write_file(redir['out'], out, redir['append']); out = ''
            if redir['err']:
                self.write_file(redir['err'], err, redir['err_append']); err = ''
            if out: sys.stdout.write(out)
            if err: sys.stderr.write(err)
            self.ret = rc; stdin_data = out

    def parse_redirect(self, seg):
        argv = []
        redir = {'in': None, 'out': None, 'append': False,
                 'err': None, 'err_append': False}
        i = 0
        while i < len(seg):
            t = seg[i]
            if t in ('>', '>>', '<', '2>', '2>>', '&>', '&>>'):
                if i + 1 >= len(seg): break
                tgt = self.expand_arg(seg[i + 1])
                if t == '<': redir['in'] = tgt
                elif t in ('>', '&>'): redir['out'] = tgt
                elif t in ('>>', '&>>'): redir['out'] = tgt; redir['append'] = True
                elif t == '2>': redir['err'] = tgt
                elif t == '2>>': redir['err'] = tgt; redir['err_append'] = True
                i += 2
            else: argv.append(t); i += 1
        return argv, redir

    def execute(self, argv, stdin_data):
        if not argv: return '', '', 0
        name, args = argv[0], argv[1:]
        fn = self.commands.get(name)
        if fn: return fn(args, stdin_data)
        deco = DECORATIVE.get(name)
        if deco: return deco(self, args, stdin_data)
        return '', f"{name}: command not found\n", 127

    # ========================================================
    #  内置命令
    # ========================================================
    def c_pwd(self, a, s): return self.cwd + '\n', '', 0

    def c_cd(self, args, s):
        target = args[0] if args else self.env.get('HOME', '/home/user')
        if target == '-': target = self.env.get('OLDPWD', self.cwd)
        node = self.get(target)
        if node is None: return '', f"bash: cd: {target}: No such file or directory\n", 1
        if node.kind != 'dir': return '', f"bash: cd: {target}: Not a directory\n", 1
        self.env['OLDPWD'] = self.cwd
        self.cwd = self.abspath(target)
        self.env['PWD'] = self.cwd
        return (self.cwd + '\n', '', 0) if args and args[0] == '-' else ('', '', 0)

    def c_ls(self, args, s):
        flags, paths = set(), []
        for a in args:
            if a.startswith('--'): continue
            if a.startswith('-') and len(a) > 1: flags.update(a[1:])
            else: paths.append(a)
        if not paths: paths = ['.']
        out, rc, multi = [], 0, len(paths) > 1
        for idx, p in enumerate(paths):
            node = self.get(p)
            if node is None:
                out.append(f"ls: cannot access '{p}': No such file or directory"); rc = 2; continue
            if multi:
                if idx > 0: out.append('')
                out.append(f"{p}:")
            if node.kind != 'dir':
                out.append(self.long_format(node, os.path.basename(p.rstrip('/')) or p)
                           if 'l' in flags else self.colorize_name(node, os.path.basename(p.rstrip('/')) or p))
                continue
            names = sorted(node.children.keys())
            if 'a' not in flags and 'A' not in flags:
                names = [n for n in names if not n.startswith('.')]
            if 't' in flags: names.sort(key=lambda n: node.children[n].mtime, reverse=True)
            if 'S' in flags: names.sort(key=lambda n: self.node_size(node.children[n]), reverse=True)
            if 'r' in flags: names.reverse()
            if 'l' in flags:
                total = sum(self.node_size(node.children[n]) for n in names)
                out.append(f"total {max(1, total // 1024)}")
                for n in names: out.append(self.long_format(node.children[n], n))
            elif '1' in flags:
                for n in names: out.append(self.colorize_name(node.children[n], n))
            else:
                if not names: continue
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

    def c_cat(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        number = any('n' in a for a in args if a.startswith('-'))
        if not files: return s, '', 0
        out = []
        for fn in files:
            if fn == '-': out.append(s); continue
            node = self.get(fn)
            if node is None: return ''.join(out), f"cat: {fn}: No such file or directory\n", 1
            if node.kind == 'dir': return ''.join(out), f"cat: {fn}: Is a directory\n", 1
            c = node.content
            if number:
                c = ''.join(f"{i+1:>6}\t{l}" for i, l in enumerate(c.splitlines(True)))
            out.append(c)
        return ''.join(out), '', 0

    def c_echo(self, args, s):
        newline, interp = True, False
        while args and re.match(r'^-[neE]+$', args[0]):
            if 'n' in args[0]: newline = False
            if 'e' in args[0]: interp = True
            args = args[1:]
        r = ' '.join(args)
        if interp: r = unescape(r)
        return r + ('\n' if newline else ''), '', 0

    def c_printf(self, args, s):
        if not args: return '', 'printf: usage: printf format [arguments]\n', 1
        fmt, vals = unescape(args[0]), args[1:]
        res, vi, i = '', 0, 0
        while i < len(fmt):
            ch = fmt[i]
            if ch == '%' and i + 1 < len(fmt):
                sp = fmt[i + 1]
                v = vals[vi] if vi < len(vals) else ''
                if sp == 's': res += v
                elif sp == 'd':
                    try: res += str(int(float(v)))
                    except Exception: res += '0'
                elif sp == 'f':
                    try: res += f"{float(v):.6f}"
                    except Exception: res += '0.000000'
                elif sp == '%': res += '%'; i += 2; continue
                else: res += '%' + sp
                vi += 1; i += 2
            else: res += ch; i += 1
        return res, '', 0

    def c_mkdir(self, args, s):
        parents = any(a.startswith('-') and 'p' in a for a in args)
        dirs = [a for a in args if not a.startswith('-')]
        if not dirs: return '', 'mkdir: missing operand\n', 1
        for p in dirs:
            if self.get(p) is not None:
                if parents: continue
                return '', f"mkdir: cannot create directory '{p}': File exists\n", 1
            parent, name = self.parent_node(p)
            if parent is None:
                if parents:
                    cur = self.fs
                    for part in self.split_path(p):
                        nxt = cur.children.get(part)
                        if nxt is None:
                            nxt = Node(part, 'dir', owner=self.user, group=self.user)
                            cur.children[part] = nxt
                        cur = nxt
                    continue
                return '', f"mkdir: cannot create directory '{p}': No such file or directory\n", 1
            parent.children[name] = Node(name, 'dir', owner=self.user, group=self.user)
        return '', '', 0

    def c_rmdir(self, args, s):
        for p in [a for a in args if not a.startswith('-')]:
            node = self.get(p)
            if node is None: return '', f"rmdir: failed to remove '{p}': No such file or directory\n", 1
            if node.kind != 'dir': return '', f"rmdir: failed to remove '{p}': Not a directory\n", 1
            if node.children: return '', f"rmdir: failed to remove '{p}': Directory not empty\n", 1
            parent, name = self.parent_node(p)
            if parent and name in parent.children: del parent.children[name]
        return '', '', 0

    def c_touch(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        if not files: return '', 'touch: missing file operand\n', 1
        for p in files:
            node = self.get(p)
            if node is not None: node.mtime = time.time(); continue
            parent, name = self.parent_node(p)
            if parent is None: return '', f"touch: cannot touch '{p}': No such file or directory\n", 1
            parent.children[name] = Node(name, 'file', owner=self.user, group=self.user)
        return '', '', 0

    def c_rm(self, args, s):
        rec = any(a.startswith('-') and ('r' in a or 'R' in a) for a in args)
        force = any(a.startswith('-') and 'f' in a for a in args)
        files = [a for a in args if not a.startswith('-')]
        if not files: return ('', '', 0) if force else ('', 'rm: missing operand\n', 1)
        rc, errs = 0, []
        for p in files:
            node = self.get(p)
            if node is None:
                if not force: errs.append(f"rm: cannot remove '{p}': No such file or directory"); rc = 1
                continue
            if node.kind == 'dir' and not rec:
                errs.append(f"rm: cannot remove '{p}': Is a directory"); rc = 1; continue
            parent, name = self.parent_node(p)
            if parent and name in parent.children: del parent.children[name]
        return '', ('\n'.join(errs) + '\n') if errs else '', rc

    def c_cp(self, args, s):
        rec = any(a.startswith('-') and ('r' in a or 'R' in a) for a in args)
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2: return '', 'cp: missing destination file operand\n', 1
        dst = files[-1]; dstnode = self.get(dst)
        for src in files[:-1]:
            snode = self.get(src)
            if snode is None: return '', f"cp: cannot stat '{src}': No such file or directory\n", 1
            if snode.kind == 'dir' and not rec: return '', f"cp: -r not specified; omitting directory '{src}'\n", 1
            if dstnode is not None and dstnode.kind == 'dir':
                dstnode.children[snode.name] = copy.deepcopy(snode)
            else:
                parent, name = self.parent_node(dst)
                if parent is None: return '', f"cp: cannot create regular file '{dst}'\n", 1
                n = copy.deepcopy(snode); n.name = name; parent.children[name] = n
        return '', '', 0

    def c_mv(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2: return '', 'mv: missing destination file operand\n', 1
        dst = files[-1]; dstnode = self.get(dst)
        for src in files[:-1]:
            snode = self.get(src)
            if snode is None: return '', f"mv: cannot stat '{src}': No such file or directory\n", 1
            parent, name = self.parent_node(src)
            if parent and name in parent.children: del parent.children[name]
            if dstnode is not None and dstnode.kind == 'dir': dstnode.children[snode.name] = snode
            else:
                p2, n2 = self.parent_node(dst)
                if p2 is None: return '', f"mv: cannot move '{src}' to '{dst}'\n", 1
                snode.name = n2; p2.children[n2] = snode
        return '', '', 0

    def c_ln(self, args, s):
        sym = any(a.startswith('-') and 's' in a for a in args)
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2: return '', 'ln: missing file operand\n', 1
        target, linkname = files[0], files[1]
        tgt = target if sym else self.abspath(target)
        parent, name = self.parent_node(linkname)
        if parent is None: return '', f"ln: failed to create link '{linkname}'\n", 1
        parent.children[name] = Node(name, 'link', content=tgt, owner=self.user, group=self.user)
        return '', '', 0

    def c_clear(self, a, s): return '\033[2J\033[H', '', 0

    def c_exit(self, a, s):
        # root 下 exit 切回 user；user 下 exit 退出程序
        if self.user == 'root':
            self.user = 'user'
            self.cwd = '/home/user'
            self.env['USER'] = 'user'
            self.env['HOME'] = '/home/user'
            self.env['LOGNAME'] = 'user'
            self.env['PWD'] = self.cwd
            return 'logout\n', '', 0
        self.running = False
        return '', '', 0

    def c_whoami(self, a, s): return self.user + '\n', '', 0

    def c_hostname(self, args, s):
        if args and args[0] in ('-I', '-i'): return fake_ip(self.host) + '\n', '', 0
        return self.host + '\n', '', 0

    def c_uname(self, args, s):
        flags = ''.join(a[1:] for a in args if a.startswith('-'))
        if 'a' in flags:
            return (f"Linux {self.host} 5.15.0-91-generic #101-PyLinux SMP "
                    f"Tue Oct 18 08:00:00 UTC 2026 x86_64 x86_64 x86_64 GNU/Linux\n"), '', 0
        parts = []
        if 's' in flags or not flags: parts.append('Linux')
        if 'n' in flags: parts.append(self.host)
        if 'r' in flags: parts.append('5.15.0-91-generic')
        if 'v' in flags: parts.append('#101-PyLinux SMP Tue Oct 18 08:00:00 UTC 2026')
        if 'm' in flags: parts.append('x86_64')
        if 'o' in flags: parts.append('GNU/Linux')
        return ' '.join(parts) + '\n', '', 0

    def c_date(self, args, s):
        t = time.localtime()
        if args and args[0].startswith('+'):
            try: return time.strftime(args[0][1:], t) + '\n', '', 0
            except Exception: return '', 'date: invalid format\n', 1
        r = time.strftime('%a %b %d %H:%M:%S %Z %Y', t)
        r = re.sub(r' 0(\d)', r'  \1', r)
        return r + '\n', '', 0

    def c_cal(self, a, s):
        t = time.localtime()
        return calendar.month(t.tm_year, t.tm_mon) + '\n', '', 0

    def c_history(self, args, s):
        if args and args[0] == '-c': self.history.clear(); return '', '', 0
        return ''.join(f"{i+1:>5}  {h}\n" for i, h in enumerate(self.history)), '', 0

    def c_which(self, args, s):
        out, rc = [], 0
        for a in args:
            if a in self.commands or a in DECORATIVE: out.append(f"/usr/bin/{a}")
            else: rc = 1
        return ('\n'.join(out) + '\n') if out else '', '', rc

    def c_type(self, args, s):
        out, rc = [], 0
        for a in args:
            if a in self.commands: out.append(f"{a} is a shell builtin")
            elif a in DECORATIVE: out.append(f"{a} is /usr/bin/{a}")
            else: out.append(f"bash: type: {a}: not found"); rc = 1
        return '\n'.join(out) + '\n', '', rc

    def c_env(self, a, s): return ''.join(f"{k}={v}\n" for k, v in self.env.items()), '', 0

    def c_printenv(self, args, s):
        if args: return ''.join(f"{self.env[a]}\n" for a in args if a in self.env), '', 0
        return self.c_env([], s)

    def c_export(self, args, s):
        for a in args:
            if '=' in a:
                k, _, v = a.partition('='); self.env[k] = v
            else: self.env.setdefault(a, '')
        return '', '', 0

    def c_unset(self, args, s):
        for a in args: self.env.pop(a, None)
        return '', '', 0

    def c_set(self, a, s): return self.c_env([], s)

    def c_alias(self, args, s):
        if not args: return ''.join(f"alias {k}='{v}'\n" for k, v in self.aliases.items()), '', 0
        for a in args:
            if '=' in a:
                k, _, v = a.partition('='); self.aliases[k] = v.strip().strip("'\"")
            else:
                if a in self.aliases: return f"alias {a}='{self.aliases[a]}'\n", '', 0
                return '', f"bash: alias: {a}: not found\n", 1
        return '', '', 0

    def c_unalias(self, args, s):
        for a in args: self.aliases.pop(a, None)
        return '', '', 0

    def _read_input(self, files, stdin):
        if not files: return stdin, None
        data = ''
        for fn in files:
            if fn == '-': data += stdin; continue
            node = self.get(fn)
            if node is None: return None, f"{fn}: No such file or directory\n"
            if node.kind == 'dir': return None, f"{fn}: Is a directory\n"
            data += node.content
        return data, None

    @staticmethod
    def _parse_n(args, default=10):
        n, rest, i = default, [], 0
        while i < len(args):
            a = args[i]
            if a == '-n' and i + 1 < len(args):
                try: n = int(args[i + 1])
                except Exception: pass
                i += 2
            elif re.match(r'^-\d+$', a): n = int(a[1:]); i += 1
            elif a.startswith('-') and len(a) > 1: i += 1
            else: rest.append(a); i += 1
        return n, rest

    def c_head(self, args, s):
        n, files = self._parse_n(args, 10)
        data, err = self._read_input(files, s)
        if data is None: return '', f"head: {err}", 1
        return ''.join(data.splitlines(True)[:n]), '', 0

    def c_tail(self, args, s):
        args = [a for a in args if a != '-f']
        n, files = self._parse_n(args, 10)
        data, err = self._read_input(files, s)
        if data is None: return '', f"tail: {err}", 1
        return ''.join(data.splitlines(True)[-n:]), '', 0

    def c_wc(self, args, s):
        flags = ''.join(a[1:] for a in args if a.startswith('-'))
        files = [a for a in args if not a.startswith('-')]
        data, err = self._read_input(files, s)
        if data is None: return '', f"wc: {err}", 1
        L, W, Ch = data.count('\n'), len(data.split()), len(data)
        if flags == 'l': return f"{L}\n", '', 0
        if flags == 'w': return f"{W}\n", '', 0
        if flags == 'c': return f"{Ch}\n", '', 0
        return f"{L:>7} {W:>7} {Ch:>7}\n", '', 0

    def c_grep(self, args, s):
        flags, pattern, files = set(), None, []
        for a in args:
            if pattern is None and a.startswith('-') and len(a) > 1: flags.update(a[1:])
            elif pattern is None: pattern = a
            else: files.append(a)
        if pattern is None: return '', 'usage: grep [OPTION]... PATTERN [FILE]...\n', 2
        try: rx = re.compile(pattern, re.IGNORECASE if 'i' in flags else 0)
        except re.error: rx = re.compile(re.escape(pattern))
        rec = 'r' in flags or 'R' in flags
        out, matched_any = [], False
        def process(name, text):
            nonlocal matched_any
            hits = []
            for idx, ln in enumerate(text.splitlines()):
                ok = bool(rx.search(ln))
                if 'v' in flags: ok = not ok
                if ok: hits.append((idx + 1, ln))
            if hits:
                matched_any = True
                if 'l' in flags: out.append(name)
                elif 'c' in flags: out.append(f"{name}:{len(hits)}")
                else:
                    for ln_no, ln in hits:
                        prefix = f"{name}:" if len(files) > 1 or rec else ''
                        if 'n' in flags: prefix += f"{ln_no}:"
                        out.append(prefix + ln)
            elif 'c' in flags: out.append(f"{name}:0")
        if rec:
            start = files[0] if files else '.'
            root = self.get(start)
            if root is None: return '', f"grep: {start}: No such file or directory\n", 2
            def walk(node, path):
                if node.kind == 'file': process(path, node.content)
                elif node.kind == 'dir':
                    for k in sorted(node.children):
                        walk(node.children[k], path.rstrip('/') + '/' + k)
            walk(root, start)
        elif files:
            for fn in files:
                node = self.get(fn)
                if node is None: out.append(f"grep: {fn}: No such file or directory"); continue
                if node.kind == 'dir': continue
                process(fn, node.content)
        else: process('(standard input)', s)
        return ('\n'.join(out) + '\n') if out else '', '', 0 if matched_any else 1

    def c_find(self, args, s):
        start, name, ftype, maxdepth, i = '.', None, None, None, 0
        while i < len(args):
            a = args[i]
            if a == '-name' and i + 1 < len(args): name = args[i + 1]; i += 2
            elif a == '-type' and i + 1 < len(args): ftype = args[i + 1]; i += 2
            elif a == '-maxdepth' and i + 1 < len(args):
                try: maxdepth = int(args[i + 1])
                except Exception: pass
                i += 2
            elif a.startswith('-'): i += 1
            else: start = a; i += 1
        root = self.get(start)
        if root is None: return '', f"find: '{start}': No such file or directory\n", 1
        results = []
        def walk(node, path, depth):
            if maxdepth is not None and depth > maxdepth: return
            ok_type = (ftype is None or
                       (ftype == 'd' and node.kind == 'dir') or
                       (ftype == 'f' and node.kind == 'file') or
                       (ftype == 'l' and node.kind == 'link'))
            ok_name = (name is None or fnmatch.fnmatchcase(node.name, name))
            if ok_type and ok_name and depth > 0: results.append(path)
            if node.kind == 'dir':
                for k in sorted(node.children):
                    np = (path.rstrip('/') + '/' + k) if path != '/' else '/' + k
                    walk(node.children[k], np, depth + 1)
        walk(root, start, 0)
        return ('\n'.join(results) + '\n') if results else '', '', 0

    def c_tree(self, args, s):
        paths = [a for a in args if not a.startswith('-')]
        path = paths[0] if paths else '.'
        root = self.get(path)
        if root is None: return '', f"tree: {path}: No such file or directory\n", 1
        lines, dirs, files = [path], 0, 0
        def walk(node, prefix):
            nonlocal dirs, files
            names = sorted(node.children)
            for i, n in enumerate(names):
                ch = node.children[n]
                last = (i == len(names) - 1)
                conn = '└── ' if last else '├── '
                lines.append(prefix + conn + self.colorize_name(ch, n))
                if ch.kind == 'dir':
                    dirs += 1; walk(ch, prefix + ('    ' if last else '│   '))
                else: files += 1
        if root.kind == 'dir':
            walk(root, '')
            lines.append(''); lines.append(f"{dirs} directories, {files} files")
        else:
            lines.append(path); lines.append('0 directories, 1 file')
        return '\n'.join(lines) + '\n', '', 0

    def c_stat(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        if not files: return '', 'stat: missing operand\n', 1
        out = []
        for p in files:
            node = self.get(p)
            if node is None: out.append(f"stat: cannot statx '{p}': No such file or directory"); continue
            size = self.node_size(node)
            mt = time.strftime('%Y-%m-%d %H:%M:%S.%f', time.localtime(node.mtime))[:-3]
            out.append(f"  File: {p}")
            out.append(f"  Size: {size:<10}\tBlocks: {max(1, size // 512):<6} IO Block: 4096   "
                       f"{'directory' if node.kind == 'dir' else 'regular file'}")
            out.append(f"Device: 801h/2049d\tInode: {abs(hash(p)) % 1000000:<10}  Links: 1")
            out.append(f"Access: ({node.perm}/{self.perm_str(node)[1:]})  "
                       f"Uid: ({1000 if node.owner == 'user' else 0}/  {node.owner})   "
                       f"Gid: ({1000 if node.group == 'user' else 0}/  {node.group})")
            out.append(f"Modify: {mt} +0800"); out.append('')
        return '\n'.join(out) + '\n', '', 0

    def c_file(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        out = []
        for p in files:
            node = self.get(p)
            if node is None: out.append(f"{p}: cannot open `{p}' (No such file or directory)")
            elif node.kind == 'dir': out.append(f"{p}: directory")
            elif node.kind == 'link': out.append(f"{p}: symbolic link to {node.content}")
            else:
                c = node.content
                if c.startswith('ELF'): out.append(f"{p}: ELF 64-bit LSB pie executable, x86-64, dynamically linked")
                elif c.startswith('#!'): out.append(f"{p}: a {c.splitlines()[0][2:]} script, ASCII text executable")
                elif '\0' in c: out.append(f"{p}: data")
                else: out.append(f"{p}: ASCII text")
        return '\n'.join(out) + '\n', '', 0

    def c_chmod(self, args, s):
        if len(args) < 2: return '', 'chmod: missing operand\n', 1
        mode = args[0]
        for p in args[1:]:
            node = self.get(p)
            if node is None: return '', f"chmod: cannot access '{p}': No such file or directory\n", 1
            if mode.isdigit(): node.perm = mode[-3:].rjust(3, '0')
            else:
                perm = list(node.perm)
                m = re.match(r'^([ugoa]*)([+\-=])([rwx]+)$', mode)
                if m:
                    whos = m.group(1) or 'a'; op = m.group(2); bits = m.group(3)
                    if 'a' in whos: whos = 'ugo'
                    for w in whos:
                        idx = {'u': 0, 'g': 1, 'o': 2}[w]; val = int(perm[idx])
                        for b in bits:
                            if b == 'r': val = (val | 4) if op != '-' else (val & ~4)
                            elif b == 'w': val = (val | 2) if op != '-' else (val & ~2)
                            elif b == 'x': val = (val | 1) if op != '-' else (val & ~1)
                        perm[idx] = str(val)
                    node.perm = ''.join(perm)
        return '', '', 0

    def c_chown(self, args, s):
        if len(args) < 2: return '', 'chown: missing operand\n', 1
        spec = args[0]
        for p in args[1:]:
            node = self.get(p)
            if node is None: return '', f"chown: cannot access '{p}': No such file or directory\n", 1
            if ':' in spec:
                o, _, g = spec.partition(':')
                if o: node.owner = o
                if g: node.group = g
            else: node.owner = spec
        return '', '', 0

    def c_id(self, a, s):
        if self.user == 'root':
            return "uid=0(root) gid=0(root) groups=0(root)\n", '', 0
        return ("uid=1000(user) gid=1000(user) groups=1000(user),"
                "4(adm),24(cdrom),27(sudo),30(dip),46(plugdev),120(lpadmin)\n"), '', 0

    def c_groups(self, a, s):
        if self.user == 'root': return 'root\n', '', 0
        return 'user adm cdrom sudo dip plugdev lpadmin\n', '', 0

    def c_seq(self, args, s):
        try:
            nums = [a for a in args if not a.startswith('-')]
            if len(nums) == 1: start, step, end = 1, 1, int(nums[0])
            elif len(nums) == 2: start, step, end = int(nums[0]), 1, int(nums[1])
            else: start, step, end = int(nums[0]), int(nums[1]), int(nums[2])
        except Exception: return '', 'seq: invalid argument\n', 1
        if step == 0: return '', 'seq: step cannot be zero\n', 1
        out, v = [], start
        while (step > 0 and v <= end) or (step < 0 and v >= end):
            out.append(str(v)); v += step
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_sleep(self, args, s):
        try: t = float(args[0]) if args else 0
        except Exception: return '', f"sleep: invalid time interval '{args[0] if args else ''}'\n", 1
        time.sleep(min(t, 10.0))
        return '', '', 0

    def c_true(self, a, s): return '', '', 0
    def c_false(self, a, s): return '', '', 1

    def c_sort(self, args, s):
        flags, files = set(), []
        for a in args:
            if a.startswith('-') and len(a) > 1: flags.update(a[1:])
            else: files.append(a)
        data, err = self._read_input(files, s)
        if data is None: return '', f"sort: {err}", 2
        lines = data.splitlines()
        if 'n' in flags:
            def key(x):
                m = re.match(r'\s*(-?\d+(?:\.\d+)?)', x)
                return float(m.group(1)) if m else 0
            lines.sort(key=key)
        else: lines.sort()
        if 'r' in flags: lines.reverse()
        if 'u' in flags:
            seen, tmp = set(), []
            for l in lines:
                if l not in seen: seen.add(l); tmp.append(l)
            lines = tmp
        return '\n'.join(lines) + ('\n' if lines else ''), '', 0

    def c_uniq(self, args, s):
        flags, files = set(), []
        for a in args:
            if a.startswith('-') and len(a) > 1: flags.update(a[1:])
            else: files.append(a)
        data, err = self._read_input(files, s)
        if data is None: return '', f"uniq: {err}", 1
        lines, out, i = data.splitlines(), [], 0
        while i < len(lines):
            j = i
            while j < len(lines) and lines[j] == lines[i]: j += 1
            count = j - i
            if 'd' in flags and count < 2: i = j; continue
            if 'u' in flags and count > 1: i = j; continue
            out.append(f"{count:>7} {lines[i]}" if 'c' in flags else lines[i])
            i = j
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_rev(self, args, s):
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"rev: {err}", 1
        return '\n'.join(l[::-1] for l in data.splitlines()) + '\n', '', 0

    def c_tac(self, args, s):
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"tac: {err}", 1
        lines = data.splitlines()
        return '\n'.join(reversed(lines)) + ('\n' if lines else ''), '', 0

    def c_nl(self, args, s):
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"nl: {err}", 1
        out = [f"{i+1:>6}\t{ln}" for i, ln in enumerate(data.splitlines())]
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_cut(self, args, s):
        delim, fields, files, i = '\t', None, [], 0
        while i < len(args):
            a = args[i]
            if a == '-d' and i + 1 < len(args): delim = args[i + 1]; i += 2
            elif a.startswith('-d') and len(a) > 2: delim = a[2:]; i += 1
            elif a == '-f' and i + 1 < len(args): fields = args[i + 1]; i += 2
            elif a.startswith('-f') and len(a) > 2: fields = a[2:]; i += 1
            elif a.startswith('-'): i += 1
            else: files.append(a); i += 1
        if fields is None: return '', 'cut: you must specify a list of bytes, characters, or fields\n', 1
        idxs = []
        for part in fields.split(','):
            if '-' in part:
                a, _, b = part.partition('-')
                try:
                    lo = int(a) if a else 1; hi = int(b) if b else 9999
                    idxs.extend(range(lo, hi + 1))
                except Exception: pass
            else:
                try: idxs.append(int(part))
                except Exception: pass
        data, err = self._read_input(files, s)
        if data is None: return '', f"cut: {err}", 1
        out = []
        for ln in data.splitlines():
            parts = ln.split(delim)
            out.append(delim.join(parts[k - 1] for k in idxs if 0 < k <= len(parts)))
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_tr(self, args, s):
        if len(args) < 2: return '', 'tr: missing operand\n', 1
        def expand(x):
            res, i = [], 0
            while i < len(x):
                if i + 2 < len(x) and x[i + 1] == '-':
                    a, b = ord(x[i]), ord(x[i + 2])
                    if a <= b: res.extend(chr(c) for c in range(a, b + 1))
                    i += 3
                else: res.append(x[i]); i += 1
            return res
        src, dst = expand(args[0]), expand(args[1])
        table = {}
        for i, ch in enumerate(src):
            table[ord(ch)] = dst[i] if i < len(dst) else (dst[-1] if dst else '')
        return s.translate(table), '', 0

    def c_sed(self, args, s):
        quiet, script, files = False, None, []
        for a in args:
            if a == '-n': quiet = True
            elif a.startswith('-'): continue
            elif script is None: script = a
            else: files.append(a)
        if script is None: return '', 'sed: no script specified\n', 1
        m = re.match(r'^s(.)(.*?)\1(.*?)\1([gi]*)$', script)
        if not m: return '', f"sed: -e expression #1, char 1: unknown command: `{script[:1]}'\n", 1
        _, old, new, flags = m.groups()
        data, err = self._read_input(files, s)
        if data is None: return '', f"sed: {err}", 1
        out = []
        for ln in data.splitlines():
            try:
                if 'g' in flags: r = re.sub(old, new, ln, flags=re.IGNORECASE if 'i' in flags else 0)
                else: r = re.sub(old, new, ln, count=1, flags=re.IGNORECASE if 'i' in flags else 0)
            except re.error: r = ln
            if quiet:
                if r != ln: out.append(r)
            else: out.append(r)
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_awk(self, args, s):
        fs, prog, files, i = None, None, [], 0
        while i < len(args):
            a = args[i]
            if a == '-F' and i + 1 < len(args): fs = args[i + 1]; i += 2
            elif a.startswith('-F'): fs = a[2:]; i += 1
            elif prog is None: prog = a; i += 1
            else: files.append(a); i += 1
        if prog is None: return '', 'awk: no program given\n', 1
        m = re.search(r'\{\s*print\s+(.+?)\s*\}', prog)
        if not m: return '', '', 0
        expr = m.group(1)
        data, err = self._read_input(files, s)
        if data is None: return '', f"awk: {err}", 1
        sep = fs if fs else None
        out = []
        for ln in data.splitlines():
            parts = ln.split(sep) if sep else ln.split()
            toks = re.findall(r'\$\d+|\$NF|"[^"]*"', expr)
            vals = []
            for t in toks:
                if t == '$NF': vals.append(parts[-1] if parts else '')
                elif t.startswith('$'):
                    try:
                        k = int(t[1:]); vals.append(parts[k - 1] if 0 < k <= len(parts) else '')
                    except Exception: vals.append('')
                else: vals.append(t.strip('"'))
            out.append(' '.join(vals))
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_base64(self, args, s):
        dec = '-d' in args or '--decode' in args
        files = [a for a in args if not a.startswith('-')]
        data, err = self._read_input(files, s)
        if data is None: return '', f"base64: {err}", 1
        try:
            if dec: return b64mod.b64decode(data.encode()).decode('utf-8', 'replace'), '', 0
            return b64mod.b64encode(data.encode()).decode() + '\n', '', 0
        except Exception as e: return '', f"base64: invalid input: {e}\n", 1

    def _digest(self, args, stdin, algo):
        files = [a for a in args if not a.startswith('-')]
        out = []
        if not files:
            return f"{hashlib.new(algo, stdin.encode()).hexdigest()}  -\n", '', 0
        for fn in files:
            node = self.get(fn)
            if node is None or node.kind != 'file':
                out.append(f"{algo}sum: {fn}: No such file or directory"); continue
            out.append(f"{hashlib.new(algo, node.content.encode()).hexdigest()}  {fn}")
        return '\n'.join(out) + '\n', '', 0

    def c_md5sum(self, args, s): return self._digest(args, s, 'md5')
    def c_sha256sum(self, args, s): return self._digest(args, s, 'sha256')

    def c_du(self, args, s):
        paths = [a for a in args if not a.startswith('-')]
        human = any('h' in a for a in args if a.startswith('-'))
        if not paths: paths = ['.']
        def total(node):
            return (sum(total(c) for c in node.children.values()) + 4096
                    if node.kind == 'dir' else self.node_size(node))
        out = []
        for p in paths:
            node = self.get(p)
            if node is None: out.append(f"du: cannot access '{p}': No such file or directory"); continue
            size = total(node)
            out.append(f"{human_size(size) if human else size // 1024}\t{p}")
        return '\n'.join(out) + '\n', '', 0

    def c_df(self, args, s):
        human = any('h' in a for a in args if a.startswith('-'))
        rows = [
            ('/dev/sda1', 52428800, 18874368, 33554432, '38%', '/'),
            ('/dev/sda2', 104857600, 41943040, 62914560, '40%', '/home'),
            ('tmpfs', 4096000, 10240, 4085760, '1%', '/run'),
            ('tmpfs', 2048000, 0, 2048000, '0%', '/dev/shm'),
            ('/dev/sda15', 106576, 6184, 100392, '6%', '/boot/efi'),
        ]
        out = [f"{'Filesystem':<15}{'Size':>8}{'Used':>8}{'Avail':>8}{'Use%':>6} Mounted on"]
        for fs, size, used, avail, pct, mnt in rows:
            if human:
                out.append(f"{fs:<15}{human_size(size*1024):>8}{human_size(used*1024):>8}"
                           f"{human_size(avail*1024):>8}{pct:>6} {mnt}")
            else:
                out.append(f"{fs:<15}{size//1024:>8}{used//1024:>8}{avail//1024:>8}{pct:>6} {mnt}")
        return '\n'.join(out) + '\n', '', 0

    def c_free(self, args, s):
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

    def c_ps(self, a, s):
        out = ["USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND",
               "root         1  0.0  0.1 167776 11232 ?        Ss   09:00   0:02 /sbin/init",
               "root         2  0.0  0.0      0     0 ?        S    09:00   0:00 [kthreadd]",
               "root       412  0.0  0.2  85432 21004 ?        Ss   09:00   0:00 /usr/sbin/sshd",
               "root       520  0.0  0.3 210432 32456 ?        Ss   09:00   0:00 /usr/sbin/nginx",
               "user      1024  0.0  0.1  21432  9216 pts/0    Ss   09:01   0:00 -bash",
               "user      1588  0.1  0.4  61234 41200 pts/0    S    09:05   0:01 python3 pylinux.py",
               "user      1602  0.0  0.0  11532  3210 pts/0    R+   09:07   0:00 ps aux"]
        return '\n'.join(out) + '\n', '', 0

    def c_uptime(self, a, s):
        up = int(time.time() - self.start_time) + 12345
        h, rem = divmod(up, 3600); m = rem // 60
        return f" {time.strftime('%H:%M:%S')} up {h}:{m:02d},  1 user,  load average: 0.08, 0.03, 0.01\n", '', 0

    def c_who(self, a, s): return "user     pts/0        2026-10-18 09:01 (:0)\n", '', 0

    def c_sudo(self, args, s):
        # sudo -i / sudo -s -> 进入 root shell
        if args and args[0] in ('-i', '-s'):
            self.user = 'root'
            self.cwd = '/root'
            self.env['USER'] = 'root'
            self.env['HOME'] = '/root'
            self.env['LOGNAME'] = 'root'
            self.env['PWD'] = self.cwd
            return '', '', 0
        # sudo su -> 走 su
        if args and args[0] == 'su':
            return self.c_su(args[1:], s)
        # 去掉 -u/-g/-p 等参数
        while args and args[0].startswith('-'):
            if args[0] in ('-u', '-g', '-p') and len(args) > 1:
                args = args[2:]
            else:
                args = args[1:]
        if not args:
            return '', 'usage: sudo command\n', 1
        # 以 root 身份执行，执行完恢复
        saved_user = self.user
        saved_cwd = self.cwd
        saved_env = dict(self.env)
        self.user = 'root'
        try:
            result = self.execute(args, s)
        finally:
            self.user = saved_user
            self.cwd = saved_cwd
            self.env = saved_env
        return result

    def c_su(self, args, s):
        target = None
        login_shell = False
        for a in args:
            if a == '-': login_shell = True
            elif not a.startswith('-'): target = a

        # 当前为 root
        if self.user == 'root':
            if target is None or target == 'root':
                return '', '', 0
            if target == 'user':
                self.user = 'user'
                self.cwd = '/home/user'
                self.env.update({'USER': 'user', 'HOME': '/home/user',
                                 'LOGNAME': 'user', 'PWD': self.cwd})
                return '', '', 0
            return '', f'su: user {target} does not exist\n', 1

        # 当前为普通用户
        if target is not None and target != 'root':
            return '', f'su: user {target} does not exist\n', 1

        # 需要密码
        sys.stdout.write('Password: ')
        sys.stdout.flush()
        try:
            pw = input()
        except (EOFError, KeyboardInterrupt):
            return '\n', '', 1
        if pw != 'root':
            return '\n', 'su: Authentication failure\n', 1

        self.user = 'root'
        if login_shell or target == 'root':
            self.cwd = '/root'
        self.env.update({'USER': 'root', 'HOME': '/root',
                         'LOGNAME': 'root', 'PWD': self.cwd})
        return '\n', '', 0

    def c_man(self, args, s):
        if not args: return "What manual page do you want?\n", '', 1
        desc = MAN_DB.get(args[0])
        if desc is None: return '', f"No manual entry for {args[0]}\n", 1
        return desc, '', 0

    def c_help(self, a, s):
        out = ["pylinux - a Python-implemented Linux shell (PyLinux v1_26_10_18)", "",
               "内置命令:"]
        line = '  '
        for n in sorted(self.commands.keys()):
            if len(line) + len(n) + 2 > 78: out.append(line); line = '  '
            line += n + '  '
        if line.strip(): out.append(line)
        out += ["", "支持: 管道 |  重定向 > >> <  逻辑 && || ;  通配符 * ?  变量 $VAR  ~",
                "外部命令: vim/git/curl/apt/systemctl/ping/ps/top/docker/kubectl 等",
                "BusyBox: busybox [--list | <applet> [args]]",
                "版本查询: plv  (plv -s 简洁 / plv -v 极简)",
                "用户切换: sudo <cmd> / sudo -i / sudo su / su",
                "exit: user 下退出程序，root 下切回 user"]
        return '\n'.join(out) + '\n', '', 0

    def c_basename(self, args, s):
        if not args: return '', 'basename: missing operand\n', 1
        p = args[0].rstrip('/')
        return (p.split('/')[-1] if p else '/') + '\n', '', 0

    def c_dirname(self, args, s):
        if not args: return '', 'dirname: missing operand\n', 1
        p = args[0].rstrip('/')
        return (p.rsplit('/', 1)[0] if '/' in p else '.') + '\n', '', 0

    def c_realpath(self, args, s): return ''.join(self.abspath(a) + '\n' for a in args), '', 0

    def c_readlink(self, args, s):
        out = []
        for a in args:
            node = self.get(a)
            if node is not None and node.kind == 'link': out.append(node.content)
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_tee(self, args, s):
        app = '-a' in args or '--append' in args
        for fn in [a for a in args if not a.startswith('-')]:
            self.write_file(fn, s, append=app)
        return s, '', 0

    def c_xargs(self, args, s):
        if not args: args = ['echo']
        items = s.split()
        return ('', '', 0) if not items else self.execute(args + items, '')

    def c_source(self, args, s):
        if not args: return '', 'source: filename argument required\n', 1
        node = self.get(args[0])
        if node is None or node.kind != 'file': return '', f"bash: {args[0]}: No such file or directory\n", 1
        for line in node.content.splitlines():
            line = line.strip()
            if line and not line.startswith('#'): self.run_line(line)
        return '', '', 0

    def c_expr(self, args, s):
        if not args: return '', 'expr: missing operand\n', 2
        e = ' '.join(args)
        e = re.sub(r'([+\-*/%])', r' \1 ', e)
        try:
            if not re.match(r'^[\d\s\+\-\*/%()]+$', e):
                return '', 'expr: non-integer argument\n', 2
            v = eval(e, {'__builtins__': {}}, {})
            return str(v) + '\n', '', 0 if v != 0 else 1
        except Exception: return '', 'expr: syntax error\n', 2

    def c_bc(self, args, s):
        out = []
        for ln in s.splitlines():
            ln = ln.strip()
            if not ln: continue
            try:
                if not re.match(r'^[\d\s\.\+\-\*/%()]+$', ln):
                    out.append('(standard_in) 1: syntax error'); continue
                v = eval(ln, {'__builtins__': {}}, {})
                out.append(str(int(v)) if isinstance(v, float) and v == int(v) else str(v))
            except Exception: out.append('(standard_in) 1: syntax error')
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_test(self, args, s):
        if args and args[-1] == ']': args = args[:-1]
        if not args: return '', '', 1
        if len(args) == 2 and args[0] in ('-f', '-d', '-e', '-z', '-n', '-s'):
            op, val = args
            if op == '-z': return '', '', 0 if val == '' else 1
            if op == '-n': return '', '', 0 if val != '' else 1
            node = self.get(val)
            if op == '-e': return '', '', 0 if node else 1
            if op == '-f': return '', '', 0 if node and node.kind == 'file' else 1
            if op == '-d': return '', '', 0 if node and node.kind == 'dir' else 1
            if op == '-s': return '', '', 0 if node and self.node_size(node) > 0 else 1
        if len(args) == 3:
            a, op, b = args
            try:
                if op in ('-eq', '-ne', '-gt', '-lt', '-ge', '-le'):
                    x, y = int(a), int(b)
                    res = {'-eq': x==y, '-ne': x!=y, '-gt': x>y,
                           '-lt': x<y, '-ge': x>=y, '-le': x<=y}[op]
                    return '', '', 0 if res else 1
            except ValueError: return '', f"test: {a}: integer expression expected\n", 2
            if op in ('=', '=='): return '', '', 0 if a == b else 1
            if op == '!=': return '', '', 0 if a != b else 1
        return '', '', 0 if args[0] else 1

    def c_watch(self, args, s):
        cmd = [a for a in args if not a.startswith('-')]
        if not cmd: return '', 'watch: no command specified\n', 1
        out, err, rc = self.execute(cmd, '')
        header = f"Every 2.0s: {' '.join(cmd):<50} {self.host}: {time.strftime('%a %b %d %H:%M:%S %Y')}\n\n"
        return header + out, err, rc

    def c_diff(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2: return '', 'diff: missing operand\n', 2
        n1, n2 = self.get(files[0]), self.get(files[1])
        if n1 is None or n2 is None:
            return '', f"diff: {files[0] if n1 is None else files[1]}: No such file or directory\n", 2
        a, b = n1.content.splitlines(), n2.content.splitlines()
        if a == b: return '', '', 0
        out = [f"--- {files[0]}", f"+++ {files[1]}"]
        for i in range(max(len(a), len(b))):
            la = a[i] if i < len(a) else None
            lb = b[i] if i < len(b) else None
            if la != lb:
                if la is not None: out.append(f"-{la}")
                if lb is not None: out.append(f"+{lb}")
        return '\n'.join(out) + '\n', '', 1

    def c_strings(self, args, s):
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"strings: {err}", 1
        found = re.findall(r'[ -~]{4,}', data)
        return '\n'.join(found) + ('\n' if found else ''), '', 0

    def c_hexdump(self, args, s):
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"hexdump: {err}", 1
        raw = data.encode()
        out = []
        for i in range(0, len(raw), 16):
            chunk = raw[i:i + 16]
            hexpart = ' '.join(f"{b:02x}" for b in chunk)
            if len(hexpart) > 23: hexpart = hexpart[:23] + ' ' + hexpart[23:]
            ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            out.append(f"{i:08x}  {hexpart:<48}  |{ascii_part}|")
        out.append(f"{len(raw):08x}")
        return '\n'.join(out) + '\n', '', 0

    def c_kill(self, args, s):
        pids = [a for a in args if not a.startswith('-')]
        if not pids: return '', 'kill: usage: kill [-s sigspec | -n signum | -sigspec] pid\n', 1
        return '', f"bash: kill: ({pids[0]}) - Operation not permitted\n", 1

    def c_jobs(self, a, s): return '', '', 0
    def c_umask(self, args, s): return ('', '', 0) if args else ('0022\n', '', 0)

    # ========================================================
    #  BusyBox applet
    # ========================================================
    def c_bb_yes(self, args, s):
        return (' '.join(args) if args else 'y') + '\n', '', 0

    def c_bb_usleep(self, args, s):
        try: us = float(args[0]) if args else 0
        except Exception: return '', 'usleep: invalid number\n', 1
        time.sleep(min(us / 1e6, 3.0))
        return '', '', 0

    def c_bb_factor(self, args, s):
        nums = args if args else s.split()
        out = []
        for t in nums:
            try: n = int(t)
            except Exception: out.append(f"factor: '{t}' is not a valid positive integer"); continue
            f, m, d = [], n, 2
            while d * d <= m:
                while m % d == 0: f.append(str(d)); m //= d
                d += 1 if d == 2 else 2
            if m > 1: f.append(str(m))
            out.append(f"{n}: {' '.join(f) if f else ''}")
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_bb_dc(self, args, s):
        if not s.strip(): return '', '', 0
        stack, out = [], []
        for tok in s.split():
            if re.match(r'^-?\d+(\.\d+)?$', tok): stack.append(float(tok))
            elif tok in '+-*/%^':
                try:
                    b, a = stack.pop(), stack.pop()
                    r = {'+': a+b, '-': a-b, '*': a*b,
                         '/': (a/b) if b else 0, '%': (a % b) if b else 0,
                         '^': a ** b}[tok]
                    stack.append(r)
                except Exception: pass
            elif tok == 'p' and stack:
                v = stack[-1]
                out.append(str(int(v)) if v == int(v) else str(v))
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_bb_timeout(self, args, s):
        if len(args) < 2: return '', 'timeout: usage: timeout SECS PROG {ARGS}\n', 1
        try: t = float(args[0])
        except Exception: return '', f"timeout: invalid time '{args[0]}'\n", 1
        if t > 10: return '', '', 124
        start = time.time()
        out, err, rc = self.execute(args[1:], s)
        return (out, err, 124) if time.time() - start >= t else (out, err, rc)

    def c_bb_cksum(self, args, s):
        import zlib
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"cksum: {err}", 1
        return f"{zlib.crc32(data.encode()) & 0xffffffff} {len(data)}\n", '', 0

    def c_bb_sum(self, args, s):
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"sum: {err}", 1
        return f"{sum(data.encode()) & 0xffff:05d} {data.count(chr(10))}\n", '', 0

    def c_bb_cmp(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2: return '', 'cmp: missing operand\n', 2
        a, b = self.get(files[0]), self.get(files[1])
        if a is None or b is None: return '', 'cmp: No such file\n', 2
        ca, cb = a.content, b.content
        if ca == cb: return '', '', 0
        for i in range(min(len(ca), len(cb))):
            if ca[i] != cb[i]: return f"{files[0]} {files[1]} differ: byte {i+1}\n", '', 1
        return f"cmp: EOF on {files[0] if len(ca) < len(cb) else files[1]}\n", '', 1

    def c_bb_comm(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        if len(files) < 2: return '', 'comm: missing operand\n', 1
        a, b = self.get(files[0]), self.get(files[1])
        if a is None or b is None: return '', 'comm: No such file\n', 1
        la, lb = sorted(a.content.splitlines()), sorted(b.content.splitlines())
        i = j = 0; out = []
        while i < len(la) or j < len(lb):
            if i < len(la) and (j >= len(lb) or la[i] < lb[j]): out.append(la[i]); i += 1
            elif j < len(lb) and (i >= len(la) or la[i] > lb[j]): out.append('\t' + lb[j]); j += 1
            else: out.append('\t\t' + la[i]); i += 1; j += 1
        return '\n'.join(out) + ('\n' if out else ''), '', 0

    def c_bb_paste(self, args, s):
        d, files, i = '\t', [], 0
        while i < len(args):
            if args[i] == '-d' and i + 1 < len(args): d = args[i + 1]; i += 2
            elif args[i].startswith('-d'): d = args[i][2:]; i += 1
            elif args[i].startswith('-'): i += 1
            else: files.append(args[i]); i += 1
        if not files: return s, '', 0
        cols = [(self.get(fn).content.splitlines() if self.get(fn) else []) for fn in files]
        rows = []
        for r in range(max((len(c) for c in cols), default=0)):
            rows.append(d.join(c[r] if r < len(c) else '' for c in cols))
        return '\n'.join(rows) + ('\n' if rows else ''), '', 0

    def c_bb_split(self, args, s):
        prefix, size, files, i = 'x', 1000, [], 0
        while i < len(args):
            if args[i] in ('-b', '-l') and i + 1 < len(args):
                try: size = int(args[i + 1].rstrip('bkm'))
                except Exception: pass
                i += 2
            elif args[i].startswith('-'): i += 1
            else: files.append(args[i]); i += 1
        data, err = self._read_input(files[:1], s)
        if data is None: return '', f"split: {err}", 1
        if len(files) > 1: prefix = files[1]
        lines = data.splitlines(True)
        for idx, start in enumerate(range(0, len(lines), max(1, size))):
            chunk = ''.join(lines[start:start + size])
            self.write_file(prefix + (chr(ord('a') + idx) if idx < 26 else str(idx)), chunk)
        return '', '', 0

    def c_bb_sha1sum(self, args, s): return self._digest(args, s, 'sha1')
    def c_bb_sha512sum(self, args, s): return self._digest(args, s, 'sha512')
    def c_bb_sha3sum(self, args, s): return self._digest(args, s, 'sha3_256')

    def c_bb_mktemp(self, args, s):
        import random as _r, string as _s
        tmpl = args[0] if args else '/tmp/tmp.XXXXXXXXXX'
        name = ''.join(_r.choice(_s.ascii_letters + _s.digits) if ch == 'X' else ch for ch in tmpl)
        parent, leaf = self.parent_node(name)
        if parent is not None:
            parent.children[leaf] = Node(leaf, 'file', content='', owner=self.user, group=self.user)
        return name + '\n', '', 0

    def c_bb_uuidgen(self, a, s):
        import uuid
        return str(uuid.uuid4()) + '\n', '', 0

    def c_bb_pidof(self, args, s):
        if not args: return '', 'pidof: missing program name\n', 1
        ps = "1 /sbin/init\n2 kthreadd\n412 sshd\n520 nginx\n1024 bash\n1588 python3\n1602 ps\n"
        out = []
        for n in args:
            for line in ps.splitlines():
                parts = line.split()
                if parts and parts[-1].endswith(n): out.append(parts[0])
        return ' '.join(out) + ('\n' if out else ''), '', 0 if out else 1

    def c_bb_pgrep(self, args, s):
        pat = [a for a in args if not a.startswith('-')]
        if not pat: return '', 'pgrep: missing pattern\n', 1
        pat = pat[0]
        lines = [("1", "init"), ("412", "sshd"), ("520", "nginx"),
                 ("1024", "-bash"), ("1588", "python3 pylinux.py")]
        out = [pid for pid, cmd in lines if pat in cmd]
        return '\n'.join(out) + ('\n' if out else ''), '', 0 if out else 1

    def c_bb_pstree(self, a, s):
        return ("systemd(1)─┬─sshd(412)───bash(1024)\n"
                "           ├─nginx(520)─┬─nginx(521)\n"
                "           │             └─nginx(522)\n"
                "           └─python3(1588)\n"), '', 0

    def c_bb_pgrep_kill(self, args, s): return self.c_kill(args, s)

    def c_bb_lsmod(self, a, s):
        return ("Module                  Size  Used by\n"
                "nf_tables             245760  0\nnfnetlink              20480  1 nf_tables\n"
                "ip_tables              32768  0\nx_tables               53248  1 ip_tables\n"
                "ext4                  1064960  1\nmbcache                16384  1 ext4\n"
                "jbd2                  167936  1 ext4\npsmouse               200704  0\n"
                "e1000                 167936  0\n"), '', 0

    def c_bb_insmod(self, args, s):
        if not args: return '', 'insmod: usage: insmod FILE [SYMBOL=VALUE]...\n', 1
        return '', f"insmod: can't insert '{args[0]}': File exists\n", 1

    def c_bb_rmmod(self, args, s):
        if not args: return '', 'rmmod: usage: rmmod [-wfa] MODULE\n', 1
        return '', f"rmmod: can't unload '{args[0]}': Operation not permitted\n", 1

    def c_bb_modprobe(self, args, s):
        if not args: return '', 'modprobe: usage: modprobe [-q] MODULE [SYMBOL=VALUE]...\n', 1
        return '', f"modprobe: FATAL: Module {args[-1]} not found in directory /lib/modules/5.15.0-91-generic\n", 1

    def c_bb_modinfo(self, args, s):
        if not args: return '', 'modinfo: missing module name\n', 1
        m = args[0]
        return (f"filename:       /lib/modules/5.15.0-91-generic/kernel/{m}.ko\n"
                "license:        GPL\nsrcversion:     ABCDEF1234567890\n"
                "depends:        \nretpoline:      Y\nintree:         Y\n"), '', 0

    def c_bb_depmod(self, a, s): return '', '', 0
    def c_bb_syslogd(self, a, s): return '', '', 0
    def c_bb_klogd(self, a, s): return '', '', 0

    def c_bb_logger(self, args, s):
        return '', f"logger: {' '.join(a for a in args if not a.startswith('-'))}\n", 0

    def c_bb_httpd(self, a, s): return '', "httpd: can't bind to ::80: Address already in use\n", 1
    def c_bb_wget(self, args, s): return _deco_wget(self, args, s)
    def c_bb_nc(self, a, s): return '', "nc: can't connect to remote host: Connection timed out\n", 1

    def c_bb_arp(self, a, s):
        return ("Address                  HWtype  HWaddress           Flags Mask            Iface\n"
                "192.168.1.1              ether   00:50:56:c0:00:08   C                     eth0\n"
                "192.168.1.100            ether   00:0c:29:12:34:56   C                     eth0\n"), '', 0

    def c_bb_arping(self, args, s):
        host = ([a for a in args if not a.startswith('-')] or ['192.168.1.1'])[0]
        return (f"ARPING {host}\n"
                f"60 bytes from 00:50:56:c0:00:08 ({host}): index=0 time=1.234 ms\n"
                f"60 bytes from 00:50:56:c0:00:08 ({host}): index=1 time=1.456 ms\n"), '', 0

    def c_bb_brctl(self, args, s):
        if args and args[0] == 'show':
            return "bridge name     bridge id               STP enabled     interfaces\n", '', 0
        return '', '', 0

    def c_bb_vconfig(self, a, s): return '', '', 0

    def c_bb_ipcalc(self, args, s):
        if not args: return '', 'ipcalc: usage: ipcalc [OPTION]... <ADDRESS>[[/]<NETMASK>]...\n', 1
        return (f"Address:\t{args[0]}\nNetmask:\t255.255.255.0 = 24\n"
                "Network:\t192.168.1.0/24\nBroadcast:\t192.168.1.255\n"
                "HostMin:\t192.168.1.1\nHostMax:\t192.168.1.254\nHosts/Net:\t254\n"), '', 0

    def c_bb_hostid(self, a, s): return '007f0101\n', '', 0
    def c_bb_logname(self, a, s): return self.user + '\n', '', 0
    def c_bb_sync(self, a, s): return '', '', 0

    def c_bb_swapon(self, a, s):
        return "NAME      TYPE      SIZE USED PRIO\n/dev/sda2 partition   2G   0B   -2\n", '', 0

    def c_bb_swapoff(self, a, s): return '', '', 0

    def c_bb_blkid(self, a, s):
        return ('/dev/sda1: UUID="abcd-1234" TYPE="ext4" PARTUUID="00000000-01"\n'
                '/dev/sda2: UUID="efgh-5678" TYPE="swap" PARTUUID="00000000-02"\n'), '', 0

    def c_bb_blockdev(self, a, s): return '', '', 0
    def c_bb_hdparm(self, a, s): return '', 'hdparm: only root can use this command\n', 1
    def c_bb_fstrim(self, a, s): return '', '', 0
    def c_bb_fsck(self, a, s): return '', '/dev/sda1: clean, 234567/3276800 files, 1234567/13107200 blocks\n', 0
    def c_bb_mkfs(self, a, s): return '', '', 0
    def c_bb_mkswap(self, a, s): return "Setting up swapspace version 1, size = 2 GiB\n", '', 0
    def c_bb_partprobe(self, a, s): return '', '', 0

    def c_bb_losetup(self, args, s):
        if args and args[0] == '-f': return '/dev/loop0\n', '', 0
        return '', '', 0

    def c_bb_mknod(self, args, s):
        if len(args) < 2: return '', 'mknod: usage: mknod [-m MODE] NAME TYPE MAJOR MINOR\n', 1
        return '', '', 0

    def c_bb_mkfifo(self, args, s):
        for p in [a for a in args if not a.startswith('-')]:
            parent, name = self.parent_node(p)
            if parent is not None:
                parent.children[name] = Node(name, 'file', content='', owner=self.user, group=self.user)
        return '', '', 0

    def c_bb_halt(self, a, s): return '', 'halt: Operation not permitted\n', 1
    def c_bb_ash(self, a, s): return '', "ash: can't access tty; job control turned off\n", 0

    def c_bb_nohup(self, args, s):
        if not args: return '', 'nohup: missing operand\n', 1
        return self.execute(args, s)

    def c_bb_nice(self, args, s):
        cmd, i = [], 0
        while i < len(args):
            a = args[i]
            if a == '-n' and i + 1 < len(args): i += 2
            elif re.match(r'^-\d+$', a) or a.startswith('-n'): i += 1
            else: cmd = args[i:]; break
        return ('', 'nice: missing operand\n', 1) if not cmd else self.execute(cmd, s)

    def c_bb_renice(self, a, s): return '', '', 0

    def c_bb_setsid(self, args, s):
        if not args: return '', 'setsid: missing command\n', 1
        return self.execute(args, s)

    def c_bb_flock(self, args, s):
        cmd = [a for a in args if not a.startswith('-')]
        if len(cmd) <= 1: return '', 'flock: usage: flock [-sxun] FD|{FILE} [-c] PROG ARGS\n', 1
        return self.execute(cmd[1:], s)

    def c_bb_taskset(self, args, s):
        cmd = [a for a in args if not a.startswith('-') and not a.startswith('0x') and not a.isdigit()]
        return ('', 'taskset: missing command\n', 1) if not cmd else self.execute(cmd, s)

    def c_bb_nproc(self, a, s): return '1\n', '', 0
    def c_bb_showkey(self, a, s): return '', "Couldn't get a file descriptor referring to the console.\n", 1
    def c_bb_loadkmap(self, a, s): return '', '', 0
    def c_bb_dumpkmap(self, a, s): return '', '', 0
    def c_bb_setkeycodes(self, a, s): return '', '', 0

    def c_bb_kbd_mode(self, args, s):
        return ('unicode mode (UTF-8)\n' if args and args[0] == '-u' else 'ASCII\n'), '', 0

    def c_bb_openvt(self, a, s): return '', '', 0
    def c_bb_deallocvt(self, a, s): return '', '', 0
    def c_bb_chvt(self, a, s): return '', '', 0
    def c_bb_setfont(self, a, s): return '', '', 0

    def c_bb_fbset(self, a, s):
        return 'mode "1024x768-76"\n    geometry 1024 768 1024 768 32\n    timings 0 0 0 0 0 0 0\n', '', 0

    def c_bb_fbsplash(self, a, s): return '', '', 0
    def c_bb_resize(self, a, s): return 'COLUMNS=80;LINES=24;export COLUMNS LINES;\n', '', 0
    def c_bb_beep(self, a, s): return '', '', 0

    def c_bb_eject(self, a, s):
        return '', 'eject: unable to eject, last error: Inappropriate ioctl for device\n', 1

    def c_bb_devmem(self, a, s): return '', 'devmem: only root can use this command\n', 1

    def c_bb_run_init(self, args, s):
        return '', ('run-init: usage: run-init [-d CAP,CAP...] [-n] [-c CONSOLE_DEV] '
                    'NEW_ROOT NEW_INIT [ARGS]\n'), 1

    def c_bb_expand(self, args, s):
        tab, files, i = 8, [], 0
        while i < len(args):
            if args[i] == '-t' and i + 1 < len(args):
                try: tab = int(args[i + 1])
                except Exception: pass
                i += 2
            elif args[i].startswith('-'): i += 1
            else: files.append(args[i]); i += 1
        data, err = self._read_input(files, s)
        if data is None: return '', f"expand: {err}", 1
        return data.expandtabs(tab), '', 0

    def c_bb_dos2unix(self, args, s):
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"dos2unix: {err}", 1
        return data.replace('\r\n', '\n'), '', 0

    def c_bb_uuencode(self, args, s):
        files = [a for a in args if not a.startswith('-')]
        data, err = self._read_input(files, s)
        if data is None: return '', f"uuencode: {err}", 1
        name = args[-1] if args else 'data'
        enc = b64mod.b64encode(data.encode()).decode()
        body = '\n'.join(enc[i:i+60] for i in range(0, len(enc), 60))
        return f"begin 644 {name}\n{body}\n`\nend\n", '', 0

    def c_bb_cryptpw(self, args, s):
        h = hashlib.sha256((args[0] if args else '').encode()).hexdigest()[:16]
        return f"$6$salt${h}\n", '', 0

    def c_bb_adduser(self, args, s):
        u = [a for a in args if not a.startswith('-')]
        if not u: return '', 'adduser: missing username\n', 1
        u = u[0]
        return (f"Adding user `{u}' ...\nAdding new group `{u}' (1001) ...\n"
                f"Adding new user `{u}' (1001) with group `{u}' ...\n"), '', 0

    def c_bb_deluser(self, a, s): return '', '', 0
    def c_bb_chpasswd(self, a, s): return '', '', 0

    def c_bb_shuf(self, args, s):
        data, err = self._read_input([a for a in args if not a.startswith('-')], s)
        if data is None: return '', f"shuf: {err}", 1
        lines = data.splitlines()
        random.shuffle(lines)
        return '\n'.join(lines) + ('\n' if lines else ''), '', 0

    def c_bb_shred(self, args, s):
        for fn in [a for a in args if not a.startswith('-')]:
            node = self.get(fn)
            if node is not None: node.content = ''
        return '', '', 0

    def c_bb_readahead(self, a, s): return '', '', 0
    def c_bb_ar(self, a, s): return '', '', 0
    def c_bb_cpio(self, a, s): return '', '', 0
    def c_bb_gzip(self, a, s): return '', '', 0
    def c_bb_findfs(self, a, s): return '', '', 0

    def c_switch_root(self, args, s):
        if len(args) < 2: return '', 'switch_root: usage: switch_root [-c /dev/console] NEW_ROOT NEW_INIT [ARGS]\n', 1
        return '', f"switch_root: failed to mount moving /dev to {args[0]}/dev: Invalid argument\n", 1

    def c_mdev(self, a, s): return '', '', 0

    def c_pivot_root(self, args, s):
        if len(args) < 2: return '', 'pivot_root: usage: pivot_root NEW_ROOT PUT_OLD\n', 1
        return '', '', 0

    def c_chroot(self, args, s):
        if len(args) < 2: return '', 'chroot: usage: chroot NEWROOT [PROG ARGS]\n', 1
        node = self.get(args[0])
        if node is None or node.kind != 'dir':
            return '', f"chroot: can't change root directory to '{args[0]}': No such file or directory\n", 1
        return self.execute(args[1:], s)


# ============================================================
#  装饰命令
# ============================================================
def _deco_top(sh, args, s):
    up = int(time.time() - sh.start_time) + 12345
    h, rem = divmod(up, 3600); m = rem // 60
    return (f"top - {time.strftime('%H:%M:%S')} up {h}:{m:02d},  1 user,  load average: 0.08, 0.03, 0.01\n"
            "Tasks: 128 total,   1 running, 127 sleeping,   0 stopped,   0 zombie\n"
            "%Cpu(s):  1.3 us,  0.7 sy,  0.0 ni, 97.8 id,  0.2 wa,  0.0 hi,  0.0 si,  0.0 st\n"
            "MiB Mem :   7895.0 total,   3276.0 free,   2131.9 used,   2487.1 buff/cache\n"
            "MiB Swap:   2048.0 total,   2048.0 free,      0.0 used.   5120.4 avail Mem\n\n"
            "    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND\n"
            "      1 root      20   0  167776  11232   8408 S   0.0   0.1   0:02.11 systemd\n"
            "    412 root      20   0   85432  21004   9024 S   0.0   0.3   0:00.45 sshd\n"
            "    520 root      20   0  210432  32456  12032 S   0.0   0.4   0:00.21 nginx\n"
            "   1024 user      20   0   21432   9216   7104 S   0.0   0.1   0:00.03 bash\n"
            "   1588 user      20   0   61234  41200  10240 S   0.1   0.5   0:01.02 python3\n"), '', 0

def _deco_ping(sh, args, s):
    host = ([a for a in args if not a.startswith('-')] or ['localhost'])[0]
    ip = fake_ip(host)
    lines = [f"PING {host} ({ip}) 56(84) bytes of data."]
    total = 0.0
    for i in range(4):
        t = round(random.uniform(5, 40), 3); total += t
        lines.append(f"64 bytes from {ip}: icmp_seq={i+1} ttl=64 time={t} ms")
    lines += ["", f"--- {host} ping statistics ---",
              "4 packets transmitted, 4 received, 0% packet loss, time 3004ms",
              f"rtt min/avg/max/mdev = {total/4:.3f}/{total/4:.3f}/{total/4:.3f}/0.000 ms"]
    return '\n'.join(lines) + '\n', '', 0

def _deco_ifconfig(sh, args, s):
    return ("eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500\n"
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
            "        loop  txqueuelen 1000  (Local Loopback)\n"), '', 0

def _deco_netstat(sh, args, s):
    return ("Active Internet connections (only servers)\n"
            "Proto Recv-Q Send-Q Local Address           Foreign Address         State\n"
            "tcp        0      0 0.0.0.0:22              0.0.0.0:*               LISTEN\n"
            "tcp        0      0 0.0.0.0:80              0.0.0.0:*               LISTEN\n"
            "tcp        0      0 127.0.0.53:53           0.0.0.0:*               LISTEN\n"
            "tcp6       0      0 :::22                   :::*                    LISTEN\n"), '', 0

def _deco_ss(sh, args, s): return _deco_netstat(sh, args, s)
def _deco_ip(sh, args, s): return _deco_ifconfig(sh, args, s)

def _deco_route(sh, args, s):
    return ("Kernel IP routing table\n"
            "Destination     Gateway         Genmask         Flags Metric Ref    Use Iface\n"
            "0.0.0.0         192.168.1.1     0.0.0.0         UG    100    0        0 eth0\n"
            "192.168.1.0     0.0.0.0         255.255.255.0   U     100    0        0 eth0\n"), '', 0

def _deco_curl(sh, args, s):
    urls = [a for a in args if not a.startswith('-')]
    if not urls: return '', "curl: try 'curl --help' for more information\n", 2
    if 'http' not in urls[0]: return '', "curl: (3) URL using bad/illegal format or missing URL\n", 3
    return ("<!DOCTYPE html>\n<html>\n<head><title>Example Domain</title></head>\n"
            "<body>\n<h1>Example Domain</h1>\n"
            "<p>This domain is for use in illustrative examples.</p>\n"
            "</body>\n</html>\n"), '', 0

def _deco_wget(sh, args, s):
    urls = [a for a in args if not a.startswith('-')]
    url = urls[0] if urls else 'http://example.com'
    name = url.rstrip('/').split('/')[-1] or 'index.html'
    ip = fake_ip('example.com')
    return (f"--{time.strftime('%Y-%m-%d %H:%M:%S')}--  {url}\n"
            f"Resolving example.com (example.com)... {ip}\n"
            f"Connecting to example.com (example.com)|{ip}|:80... connected.\n"
            "HTTP request sent, awaiting response... 200 OK\n"
            "Length: 1256 (1.2K) [text/html]\n"
            f"Saving to: '{name}'\n\n"
            f"{name:<30} 100%[=====================================>]   1.23K  --.-KB/s    in 0s\n\n"
            f"{time.strftime('%Y-%m-%d %H:%M:%S')} (12.3 MB/s) - '{name}' saved [1256/1256]\n"), '', 0

def _deco_ssh(sh, args, s):
    host = ([a for a in args if not a.startswith('-')] or ['localhost'])[0]
    if '@' in host: host = host.split('@', 1)[1]
    return '', f"ssh: connect to host {host} port 22: Connection timed out\n", 255

def _deco_scp(sh, args, s): return '', "ssh: connect to host: Connection timed out\nlost connection\n", 1

def _deco_rsync(sh, args, s):
    return ("sending incremental file list\n\n"
            "sent 76 bytes  received 12 bytes  176.00 bytes/sec\n"
            "total size is 0  speedup is 0.00\n"), '', 0

def _deco_apt(sh, args, s):
    if not args:
        return ("apt 2.4.10 (amd64)\nUsage: apt [options] command\n\n"
                "Commands:\n  list - list packages\n  search - search in package descriptions\n"
                "  show - show package details\n  install - install packages\n"
                "  remove - remove packages\n  update - update list of available packages\n"
                "  upgrade - upgrade the system\n"), '', 0
    sub = args[0]
    if sub == 'update':
        return ("Hit:1 http://archive.pylinux.org/pylinux formal InRelease\n"
                "Hit:2 http://security.pylinux.org/pylinux formal-security InRelease\n"
                "Reading package lists... Done\nBuilding dependency tree... Done\n"
                "Reading state information... Done\nAll packages are up to date.\n"), '', 0
    if sub == 'upgrade':
        return ("Reading package lists... Done\nBuilding dependency tree... Done\n"
                "Reading state information... Done\nCalculating upgrade... Done\n"
                "0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.\n"), '', 0
    if sub == 'install':
        pkgs = [a for a in args[1:] if not a.startswith('-')]
        if not pkgs: return '', 'E: Invalid operation install\n', 100
        pkg = pkgs[0]
        return (f"Reading package lists... Done\nBuilding dependency tree... Done\n"
                f"Reading state information... Done\n"
                f"The following NEW packages will be installed:\n  {pkg}\n"
                "0 upgraded, 1 newly installed, 0 to remove and 0 not upgraded.\n"
                "Need to get 1,234 kB of archives.\n"
                "After this operation, 4,567 kB of additional disk space will be used.\n"
                f"Get:1 http://archive.pylinux.org/pylinux formal/main amd64 {pkg} amd64 1.0-1 [1,234 kB]\n"
                "Fetched 1,234 kB in 0s (5,678 kB/s)\n"
                f"Selecting previously unselected package {pkg}.\n"
                f"Unpacking {pkg} (1.0-1) ...\nSetting up {pkg} (1.0-1) ...\n"
                "Processing triggers for man-db (2.10.2-1) ...\n"), '', 0
    if sub in ('list', 'search', 'show'):
        return ("Listing...\nbash/formal,now 5.1-6 amd64 [installed]\n"
                "coreutils/formal,now 8.32-4 amd64 [installed]\n"
                "python3/formal,now 3.10.6 amd64 [installed]\n"), '', 0
    return '', f"E: Invalid operation {sub}\n", 100

def _deco_systemctl(sh, args, s):
    sub = args[0] if args else 'status'
    if sub == 'status':
        return ("● PyLinux\n    State: running\n     Jobs: 0 queued\n   Failed: 0 units\n"
                "    Since: Sun 2026-10-18 09:00:00 CST; 2h 5min ago\n"
                "   CGroup: /system.slice\n           ├─1 /sbin/init splash\n"
                "           ├─412 /usr/sbin/sshd -D\n"
                "           └─520 nginx: master process /usr/sbin/nginx\n"), '', 0
    if sub == 'list-units':
        return ("  UNIT                     LOAD   ACTIVE SUB     DESCRIPTION\n"
                "  cron.service             loaded active running Regular background program processing daemon\n"
                "  nginx.service            loaded active running A high performance web server\n"
                "  ssh.service              loaded active running OpenBSD Secure Shell server\n"), '', 0
    return '', '', 0

def _deco_git(sh, args, s):
    if not args:
        return ("usage: git [--version] [--help] <command> [<args>]\n\n"
                "These are common Git commands:\n\n"
                "   clone     Clone a repository\n   init      Create an empty Git repository\n"
                "   add       Add file contents to the index\n   commit    Record changes to the repository\n"
                "   status    Show the working tree status\n   log       Show commit logs\n"
                "   push      Update remote refs\n"), '', 0
    sub = args[0]
    if sub == 'status':
        return ("On branch main\nYour branch is up to date with 'origin/main'.\n\n"
                "Changes not staged for commit:\n"
                "  (use \"git add <file>...\" to update what will be committed)\n"
                "\tmodified:   main.py\n\n"
                "no changes added to commit (use \"git add\" and/or \"git commit -a\")\n"), '', 0
    if sub == 'log':
        return ("commit 8f2a1c9d4e5b6a7c8d9e0f1a2b3c4d5e6f7a8b9c (HEAD -> main, origin/main)\n"
                "Author: User <user@PyLinux>\nDate:   Sun Oct 18 10:23:45 2026 +0800\n\n"
                "    initial commit\n"), '', 0
    if sub == 'init': return "Initialized empty Git repository in /home/user/projects/demo/.git/\n", '', 0
    if sub == 'branch': return "* main\n  dev\n", '', 0
    return '', '', 0

def _deco_vim(sh, args, s):
    files = [a for a in args if not a.startswith('-')]
    name = files[0] if files else ''
    content = ''
    node = sh.get(name) if name else None
    if node is not None and node.kind == 'file': content = node.content
    lines = content.splitlines()[:20] if content else ['~'] * 5
    body = '\n'.join(f"{ln:<70}" for ln in lines)
    return (f"{body}\n~\n~\n~\n"
            f"\"{name}\" {'[New]' if not content else f'{len(content.splitlines())}L, {len(content)}B'}"
            f"                                                   1,1           All\n"), '', 0

def _deco_nano(sh, args, s):
    files = [a for a in args if not a.startswith('-')]
    name = files[0] if files else ''
    return (f"  GNU nano 6.2                                   {name}\n"
            + "\n" * 18 +
            "^G Help      ^O Write Out  ^W Where Is   ^K Cut        ^T Execute\n"
            "^X Exit      ^R Read File  ^\\ Replace    ^U Paste      ^J Justify\n"), '', 0

def _deco_less(sh, args, s):
    files = [a for a in args if not a.startswith('-')]
    if files:
        node = sh.get(files[0])
        if node is not None and node.kind == 'file': return node.content, '', 0
    return s, '', 0

def _deco_python(sh, args, s):
    if not args:
        return ("Python 3.10.12 (main, Nov 20 2023, 15:14:05) [GCC 11.4.0] on linux\n"
                "Type \"help\", \"copyright\", \"credits\" or \"license\" for more information.\n"
                ">>> \n"), '', 0
    if args[0] in ('--version', '-V'): return 'Python 3.10.12\n', '', 0
    files = [a for a in args if not a.startswith('-')]
    if files:
        node = sh.get(files[0])
        if node is None:
            return '', f"python3: can't open file '{files[0]}': [Errno 2] No such file or directory\n", 2
    return '', '', 0

def _deco_pip(sh, args, s):
    if not args or args[0] == '--version':
        return "pip 22.0.2 from /usr/lib/python3/dist-packages/pip (python 3.10)\n", '', 0
    if args[0] == 'list':
        return ("Package    Version\n---------- -------\n"
                "pip        22.0.2\nsetuptools 59.6.0\nwheel      0.37.1\n"), '', 0
    if args[0] in ('install', 'uninstall'):
        pkgs = [a for a in args[1:] if not a.startswith('-')]
        pkg = pkgs[0] if pkgs else 'package'
        if args[0] == 'install':
            return (f"Collecting {pkg}\n  Downloading {pkg}-1.0.0-py3-none-any.whl (10 kB)\n"
                    f"Installing collected packages: {pkg}\nSuccessfully installed {pkg}-1.0.0\n"), '', 0
        return f"Successfully uninstalled {pkg}-1.0.0\n", '', 0
    return '', '', 0

def _deco_gcc(sh, args, s):
    if '-v' in args or '--version' in args:
        return ("gcc (PyLinux 11.4.0-1) 11.4.0\n"
                "Copyright (C) 2021 Free Software Foundation, Inc.\n"), '', 0
    files = [a for a in args if not a.startswith('-')]
    if files and sh.get(files[0]) is None:
        return '', f"gcc: error: {files[0]}: No such file or directory\n", 1
    if not files: return '', 'gcc: fatal error: no input files\ncompilation terminated.\n', 1
    return '', '', 0

def _deco_make(sh, args, s):
    t = ([a for a in args if not a.startswith('-')] or ['all'])[0]
    return ("cleaned\n" if t == 'clean' else "building demo...\nok\n"), '', 0

def _deco_tar(sh, args, s):
    if '-t' in args or '--list' in args:
        return "demo/\ndemo/main.py\ndemo/README.md\n", '', 0
    return '', '', 0

def _deco_zip(sh, args, s):
    files = [a for a in args if not a.startswith('-')]
    if len(files) < 2: return '', 'zip error: Nothing to do!\n', 12
    return f"  adding: {files[1]} (deflated 42%)\n", '', 0

def _deco_unzip(sh, args, s): return "Archive:  archive.zip\n  inflating: file.txt\n", '', 0

def _deco_lsof(sh, args, s):
    return ("COMMAND    PID USER   FD   TYPE DEVICE SIZE/OFF NODE NAME\n"
            "systemd      1 root  cwd    DIR    8,1     4096    2 /\n"
            "sshd       412 root    3u  IPv4  18274      0t0  TCP *:22 (LISTEN)\n"
            "nginx      520 root    6u  IPv4  19283      0t0  TCP *:80 (LISTEN)\n"
            "python3   1588 user    3r   REG    8,1     2345  123 /home/user/hello.txt\n"), '', 0

def _deco_lsblk(sh, args, s):
    return ("NAME   MAJ:MIN RM   SIZE RO TYPE MOUNTPOINTS\n"
            "sda      8:0    0    50G  0 disk\n├─sda1   8:1    0  49.9G  0 part /\n"
            "└─sda15  8:15   0   106M  0 part /boot/efi\nsr0     11:0    1  1024M  0 rom\n"), '', 0

def _deco_mount(sh, args, s):
    return ("sysfs on /sys type sysfs (rw,nosuid,nodev,noexec,relatime)\n"
            "proc on /proc type proc (rw,nosuid,nodev,noexec,relatime)\n"
            "udev on /dev type devtmpfs (rw,nosuid,relatime,size=4025080k,nr_inodes=1006270,mode=755)\n"
            "/dev/sda1 on / type ext4 (rw,relatime)\n"
            "tmpfs on /run type tmpfs (rw,nosuid,nodev,noexec,relatime,size=812800k,mode=755)\n"), '', 0

def _deco_iptables(sh, args, s):
    return ("Chain INPUT (policy ACCEPT)\ntarget     prot opt source               destination\n"
            "ACCEPT     tcp  --  0.0.0.0/0            0.0.0.0/0            tcp dpt:22\n"
            "ACCEPT     tcp  --  0.0.0.0/0            0.0.0.0/0            tcp dpt:80\n\n"
            "Chain FORWARD (policy ACCEPT)\ntarget     prot opt source               destination\n\n"
            "Chain OUTPUT (policy ACCEPT)\ntarget     prot opt source               destination\n"), '', 0

def _deco_nmap(sh, args, s):
    host = ([a for a in args if not a.startswith('-')] or ['localhost'])[-1]
    return (f"Starting Nmap 7.80 ( https://nmap.org ) at {time.strftime('%Y-%m-%d %H:%M')} CST\n"
            f"Nmap scan report for {host} ({fake_ip(host)})\n"
            "Host is up (0.00012s latency).\nNot shown: 997 closed ports\n"
            "PORT   STATE SERVICE\n22/tcp open  ssh\n80/tcp open  http\n443/tcp open https\n\n"
            "Nmap done: 1 IP address (1 host up) scanned in 0.15 seconds\n"), '', 0

def _deco_dmesg(sh, args, s):
    return ("[    0.000000] Linux version 5.15.0-91-generic (buildd@pylinux) (gcc 11.4.0) #101-PyLinux SMP\n"
            "[    0.000000] Command line: BOOT_IMAGE=/vmlinuz-5.15.0-91-generic root=/dev/sda1 ro quiet\n"
            "[    0.012345] Memory: 7895236K/8388608K available\n"
            "[    0.123456] CPU0: Intel(R) Core(TM) i7-8700 CPU @ 3.20GHz\n"
            "[    1.234567] EXT4-fs (sda1): mounted filesystem with ordered data mode\n"), '', 0

def _deco_journalctl(sh, args, s):
    now = time.strftime('%b %d %H:%M:%S')
    return (f"{now} PyLinux systemd[1]: Started OpenBSD Secure Shell server.\n"
            f"{now} PyLinux sshd[412]: Server listening on 0.0.0.0 port 22.\n"
            f"{now} PyLinux systemd[1]: Started A high performance web server.\n"), '', 0

def _deco_docker(sh, args, s):
    if not args:
        return ("Usage:  docker [OPTIONS] COMMAND\n\nCommon Commands:\n"
                "  run     Create and run a new container from an image\n"
                "  ps      List containers\n  images  List images\n"
                "  pull    Download an image from a registry\n"), '', 0
    if args[0] == 'ps':
        return ("CONTAINER ID   IMAGE          COMMAND                  CREATED        STATUS        PORTS                  NAMES\n"
                "a1b2c3d4e5f6   nginx:latest   \"/docker-entrypoint.…\"   2 hours ago    Up 2 hours    0.0.0.0:8080->80/tcp   web\n"
                "f6e5d4c3b2a1   redis:7        \"docker-entrypoint.s…\"   2 hours ago    Up 2 hours    6379/tcp               cache\n"), '', 0
    if args[0] == 'images':
        return ("REPOSITORY   TAG       IMAGE ID       CREATED       SIZE\n"
                "nginx        latest    605c77e624dd   2 weeks ago   141MB\n"
                "redis        7         7614ae9453d1   2 weeks ago   113MB\n"
                "pylinux      v1        ba6acccedd29   3 weeks ago   77.8MB\n"), '', 0
    return '', '', 0

def _deco_kubectl(sh, args, s):
    if not args:
        return ("kubectl controls the Kubernetes cluster manager.\n\nBasic Commands:\n"
                "  get         Display one or many resources\n"
                "  describe    Show details of a specific resource\n"
                "  apply       Apply a configuration to a resource\n"), '', 0
    if args[0] == 'get':
        return ("NAME                     READY   STATUS    RESTARTS   AGE\n"
                "nginx-6799fc88d8-8x2k9   1/1     Running   0          2h\n"
                "redis-5f4d9c8b7d-pq3mz   1/1     Running   0          2h\n"), '', 0
    return '', '', 0

def _deco_node(sh, args, s):
    if '--version' in args or '-v' in args: return 'v18.19.0\n', '', 0
    return '', 'Welcome to Node.js v18.19.0.\nType ".help" for more information.\n', 0

def _deco_npm(sh, args, s):
    if '--version' in args or '-v' in args: return '9.2.0\n', '', 0
    if args and args[0] == 'list':
        return "demo@1.0.0 /home/user/projects/demo\n└── (empty)\n", '', 0
    return '', '', 0

def _deco_java(sh, args, s):
    return ('openjdk version "17.0.9" 2026-10-17\n'
            'OpenJDK Runtime Environment (build 17.0.9+9-PyLinux-122)\n'
            'OpenJDK 64-Bit Server VM (build 17.0.9+9-PyLinux-122, mixed mode)\n'), '', 0

def _deco_go(sh, args, s): return 'go version go1.21.5 linux/amd64\n', '', 0
def _deco_mysql(sh, args, s): return '', "ERROR 2002 (HY000): Can't connect to local MySQL server through socket '/var/run/mysqld/mysqld.sock' (2)\n", 1
def _deco_psql(sh, args, s): return '', 'psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed\n', 2
def _deco_redis_cli(sh, args, s): return '', "Could not connect to Redis at 127.0.0.1:6379: Connection refused\n", 1

def _deco_crontab(sh, args, s):
    if args and args[0] == '-l':
        return ("# m h  dom mon dow   command\n"
                "0 3 * * * /usr/bin/apt-get update > /dev/null 2>&1\n"), '', 0
    return '', '', 0

def _deco_useradd(sh, args, s): return '', '', 0
def _deco_passwd(sh, args, s): return '', 'passwd: Authentication token manipulation error\npasswd: password unchanged\n', 1

def _deco_fdisk(sh, args, s):
    return ("Disk /dev/sda: 50 GiB, 53687091200 bytes, 104857600 sectors\n"
            "Units: sectors of 1 * 512 = 512 bytes\n"
            "Sector size (logical/physical): 512 bytes / 512 bytes\n\n"
            "Device     Boot Start       End   Sectors Size Id Type\n"
            "/dev/sda1  *     2048 104855551 104853504  50G 83 Linux\n"
            "/dev/sda15     104855552 104857599      2048   1M ef EFI (FAT-12/16/32)\n"), '', 0

def _deco_dd(sh, args, s): return '', "dd: failed to open '/dev/zero': Permission denied\n", 1

def _deco_strace(sh, args, s):
    return ("execve(\"/bin/true\", [\"true\"], 0x7ffd...) = 0\n"
            "arch_prctl(ARCH_SET_FS, 0x7f...) = 0\n"
            "exit_group(0)                           = ?\n+++ exited with 0 +++\n"), '', 0

def _deco_gdb(sh, args, s):
    return ("GNU gdb (PyLinux 12.1-1) 12.1\n"
            "Copyright (C) 2026 Free Software Foundation, Inc.\n"
            "Type \"show copying\" and \"show warranty\" for details.\n"
            "(gdb) quit\n"), '', 0

def _deco_ldd(sh, args, s):
    if not [a for a in args if not a.startswith('-')]: return '', 'ldd: missing file arguments\n', 1
    return ("\tlinux-vdso.so.1 (0x00007ffd...)\n"
            "\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f...)\n"
            "\t/lib64/ld-linux-x86-64.so.2 (0x00007f...)\n"), '', 0

def _deco_traceroute(sh, args, s):
    host = ([a for a in args if not a.startswith('-')] or ['example.com'])[0]
    return (f"traceroute to {host} ({fake_ip(host)}), 30 hops max, 60 byte packets\n"
            " 1  _gateway (192.168.1.1)  1.234 ms  1.456 ms  1.678 ms\n"
            " 2  10.0.0.1 (10.0.0.1)  5.678 ms  5.890 ms  6.012 ms\n"
            f" 3  {host} ({fake_ip(host)})  23.456 ms  23.789 ms  24.012 ms\n"), '', 0

def _deco_nslookup(sh, args, s):
    host = ([a for a in args if not a.startswith('-')] or ['example.com'])[0]
    return ("Server:\t\t127.0.0.53\nAddress:\t127.0.0.53#53\n\n"
            f"Non-authoritative answer:\nName:\t{host}\nAddress: {fake_ip(host)}\n"), '', 0

def _deco_tcpdump(sh, args, s):
    return ("tcpdump: verbose output suppressed, use -v[v]... for full protocol decode\n"
            "listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes\n"
            f"{time.strftime('%H:%M:%S')}.123456 IP 192.168.1.100.54321 > 142.250.72.14.443: Flags [P.]\n"
            "4 packets captured\n4 packets received by filter\n0 packets dropped by kernel\n"), '', 0

def _deco_systemd_analyze(sh, args, s):
    return "Startup finished in 3.456s (kernel) + 12.345s (userspace) = 15.801s\n", '', 0


DECORATIVE = {
    'top': _deco_top, 'htop': _deco_top,
    'ping': _deco_ping, 'ifconfig': _deco_ifconfig, 'ip': _deco_ip,
    'netstat': _deco_netstat, 'ss': _deco_ss, 'route': _deco_route,
    'curl': _deco_curl, 'wget': _deco_wget,
    'ssh': _deco_ssh, 'scp': _deco_scp, 'rsync': _deco_rsync,
    'apt': _deco_apt, 'apt-get': _deco_apt, 'dpkg': _deco_apt,
    'systemctl': _deco_systemctl, 'service': _deco_systemctl,
    'git': _deco_git,
    'vim': _deco_vim, 'vi': _deco_vim, 'nano': _deco_nano, 'emacs': _deco_nano,
    'less': _deco_less, 'more': _deco_less,
    'python': _deco_python, 'python3': _deco_python,
    'pip': _deco_pip, 'pip3': _deco_pip,
    'gcc': _deco_gcc, 'g++': _deco_gcc, 'cc': _deco_gcc,
    'make': _deco_make, 'cmake': _deco_make,
    'tar': _deco_tar, 'zip': _deco_zip, 'unzip': _deco_unzip,
    'lsof': _deco_lsof, 'lsblk': _deco_lsblk,
    'mount': _deco_mount, 'umount': _deco_mount,
    'iptables': _deco_iptables, 'nmap': _deco_nmap,
    'dmesg': _deco_dmesg, 'journalctl': _deco_journalctl,
    'docker': _deco_docker, 'kubectl': _deco_kubectl,
    'node': _deco_node, 'npm': _deco_npm,
    'java': _deco_java, 'javac': _deco_java, 'go': _deco_go,
    'mysql': _deco_mysql, 'psql': _deco_psql, 'redis-cli': _deco_redis_cli,
    'crontab': _deco_crontab, 'useradd': _deco_useradd, 'userdel': _deco_useradd,
    'passwd': _deco_passwd, 'fdisk': _deco_fdisk, 'dd': _deco_dd,
    'strace': _deco_strace, 'ltrace': _deco_strace, 'gdb': _deco_gdb,
    'ldd': _deco_ldd, 'traceroute': _deco_traceroute,
    'nslookup': _deco_nslookup, 'tcpdump': _deco_tcpdump,
    'systemd-analyze': _deco_systemd_analyze,
    'reboot': lambda sh, a, s: ('', 'reboot: Operation not permitted\n', 1),
    'shutdown': lambda sh, a, s: ('', 'shutdown: Operation not permitted\n', 1),
    'poweroff': lambda sh, a, s: ('', 'poweroff: Operation not permitted\n', 1),
    'who': lambda sh, a, s: ("user     pts/0        2026-10-18 09:01 (:0)\n", '', 0),
    'w': lambda sh, a, s: (" 09:30:00 up  2:30,  1 user,  load average: 0.08, 0.03, 0.01\n"
                           "USER     TTY      FROM             LOGIN@   IDLE   JCPU   PCPU WHAT\n"
                           "user     pts/0    :0               09:01    0.00s  0.12s  0.01s bash\n", '', 0),
    'last': lambda sh, a, s: ("user     pts/0        :0               Sun Oct 18 09:01   still logged in\n"
                              "reboot   system boot  5.15.0-91-generi Sun Oct 18 08:58   still running\n", '', 0),
    'uptime': lambda sh, a, s: sh.c_uptime(a, s),
}


# ============================================================
#  man
# ============================================================
MAN_DB = {
    'ls': "LS(1)  User Commands  LS(1)\n\nNAME\n    ls - list directory contents\n\n"
          "SYNOPSIS\n    ls [OPTION]... [FILE]...\n\n"
          "OPTIONS\n    -a, --all       do not ignore entries starting with .\n"
          "    -l              use a long listing format\n"
          "    -h, --human-readable  with -l, print sizes like 1K 234M 2G\n"
          "    -R              list subdirectories recursively\n"
          "    -t              sort by time, newest first\n",
    'cd': "CD(1)  Bash Builtins  CD(1)\n\nNAME\n    cd - Change the shell working directory\n",
    'cat': "CAT(1)  User Commands  CAT(1)\n\nNAME\n    cat - concatenate files and print on the standard output\n",
    'echo': "ECHO(1)  User Commands  ECHO(1)\n\nNAME\n    echo - display a line of text\n",
    'grep': "GREP(1)  User Commands  GREP(1)\n\nNAME\n    grep - print lines that match patterns\n",
    'find': "FIND(1)  General Commands Manual  FIND(1)\n\nNAME\n    find - search for files in a directory hierarchy\n",
    'rm': "RM(1)  User Commands  RM(1)\n\nNAME\n    rm - remove files or directories\n"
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
    'busybox': "BUSYBOX(1)  General Commands Manual  BUSYBOX(1)\n\n"
               "NAME\n    BusyBox - The Swiss Army Knife of Embedded Linux\n\n"
               "SYNTAX\n    busybox <applet> [arguments...]\n",
    'plv': "PLV(1)  PyLinux Tools  PLV(1)\n\n"
           "NAME\n    plv - PyLinuxVersion，显示 PyLinux 版本与系统信息\n\n"
           "SYNOPSIS\n    plv [-s|--short] [-v|--version]\n\n"
           "OPTIONS\n"
           "    -s, --short    只打印一行版本号\n"
           "    -v, --version  打印 plv 命令自身的版本号\n\n"
           "DESCRIPTION\n"
           "    plv 是 PyLinux 的专属版本查询命令，等同于 neofetch 风格\n"
           "    的 PyLinux 信息面板。不带参数时输出 ASCII Logo 和完整\n"
           "    系统信息(OS / Kernel / Build / Arch / Uptime / Python 等)。\n",
    'su': "SU(1)  User Commands  SU(1)\n\nNAME\n    su - run a command with substitute user and group ID\n\n"
          "SYNOPSIS\n    su [options] [-] [user [argument...]]\n\n"
          "DESCRIPTION\n    PyLinux 中：su 密码为 root，可切换到 root 用户。\n"
          "    root 下执行 su user 或 exit 可切回 user。\n",
    'sudo': "SUDO(8)  System Manager's Manual  SUDO(8)\n\nNAME\n    sudo - execute a command as another user\n\n"
            "SYNOPSIS\n    sudo [-i|-s] [command]\n\n"
            "DESCRIPTION\n    PyLinux 中 sudo 无需密码：\n"
            "    sudo <cmd>   以 root 身份执行命令，执行完恢复\n"
            "    sudo -i      进入 root shell\n"
            "    sudo su      等同于 sudo -i\n",
}


# ============================================================
#  启动
# ============================================================
def main():
    try:
        BootSequence().run()
    except KeyboardInterrupt:
        print()
        sys.exit(0)
    sh = Shell()
    try:
        sh.run()
    except KeyboardInterrupt:
        print()
    sys.stdout.write('\n')


if __name__ == '__main__':
    main()