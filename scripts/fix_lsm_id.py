#!/usr/bin/env python3
"""给 SukiSU(40726) 打 6.12 lsm_id 适配补丁。
6.12 起 security_add_hooks() 第三参已从 const char* 改为 const struct lsm_id *。
"""
import io, sys

p = sys.argv[1]
s = io.open(p, encoding='utf-8').read()

if 'ksu_lsmid' in s:
    print('已包含 ksu_lsmid，跳过')
    sys.exit(0)

old = (
    'void __init ksu_lsm_hook_init(void)\n'
    '{\n'
    '#if LINUX_VERSION_CODE >= KERNEL_VERSION(4, 11, 0)\n'
    '    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), "ksu");\n'
    '#else'
)

new = (
    '#if LINUX_VERSION_CODE >= KERNEL_VERSION(6, 12, 0)\n'
    '/* 6.12 起第三参改为 const struct lsm_id * */\n'
    'static struct lsm_id ksu_lsmid = { .name = "ksu", .id = 0 };\n'
    '#endif\n'
    '\n'
    'void __init ksu_lsm_hook_init(void)\n'
    '{\n'
    '#if LINUX_VERSION_CODE >= KERNEL_VERSION(6, 12, 0)\n'
    '    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), &ksu_lsmid);\n'
    '#elif LINUX_VERSION_CODE >= KERNEL_VERSION(4, 11, 0)\n'
    '    security_add_hooks(ksu_hooks, ARRAY_SIZE(ksu_hooks), "ksu");\n'
    '#else'
)

if old not in s:
    print('ERROR: lsm_hook.c 模式未匹配，无法打补丁', file=sys.stderr)
    sys.exit(1)

io.open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
print('已打 6.12 lsm_id 适配补丁')
