import json, re, html, os, sys
sys.path.insert(0, '/home/claude/wk')
from sec import W, sections

def drop_tables(t):
    out = []; d = 0
    for line in t.split('\n'):
        s = line.strip()
        if s.startswith('{|'): d += 1; continue
        if d and s.startswith('|}'): d -= 1; continue
        if not d: out.append(line)
    return '\n'.join(out)

def split_params(body):
    parts = [p for p in body.split('|')]
    name = parts[0].strip(); pos = []; kw = {}
    for p in parts[1:]:
        m = re.match(r'^\s*([\w ]+?)\s*=(.*)$', p, re.S)
        if m and '\n' not in m.group(1): kw[m.group(1).strip().lower()] = m.group(2).strip()
        else: pos.append(p.strip())
    return name, pos, kw

LINKT = {'itemlink', 'iconlink', 'gamelink', 'wikipedia', 'creature link', 'creaturelink', 'link', 'tooltip', 'hovernote', 'sic', 'dv'}
def tmpl(m):
    body = m.group(1)
    name, pos, kw = split_params(body)
    n = name.lower()
    if n == '!': return '\x01'
    if n in LINKT:
        if 'text' in kw and kw['text']: return kw['text']
        return pos[0] if pos else ''
    if n == 'key': return pos[0] if pos else ''
    if n == 'attackinfo':
        nm = pos[0] if pos else ''; kb = kw.get('keybinds', '').strip()
        KB = {'primary': 'đòn chính', 'secondary': 'đòn phụ', 'jump': 'nhảy', 'crouch': 'ngồi', 'sprint': 'chạy nhanh', 'prone': 'nằm', 'reload': 'nạp đạn'}
        kb = KB.get(kb.lower(), re.sub(r'(?i)^special\s*(\d+)', r'đặc biệt \1', kb))
        desc = [p for p in pos[1:] if p]
        head = "'''" + nm + "'''" + (' (' + kb + ')' if kb and not kb.startswith('\x02') else '')
        extra = []
        sc = kw.get('staminacost', '').strip(); iv = kw.get('interval', '').strip()
        if sc and sc.lower() != 'hide': extra.append('tốn ' + sc + ' thể lực')
        if iv and iv.lower() != 'hide': extra.append('hồi chiêu ' + iv)
        if extra: head += ' · ' + ', '.join(extra)
        return '\n* ' + head + ''.join('\n** ' + d.replace('\n', ' ') for d in desc) + '\n'
    if n == 'dossiertext':
        r = []
        if kw.get('wild'): r.append("'''Hoang dã:''' " + kw['wild'])
        if kw.get('domesticated'): r.append("'''Đã thuần:''' " + kw['domesticated'])
        return '\n\n'.join(r)
    if n in ('quote',): return '\n' + (pos[0] if pos else '') + '\n'
    return ''

def conv(t):
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    t = re.sub(r'<ref[^>/]*/>', '', t)
    t = re.sub(r'<ref.*?</ref>', '', t, flags=re.S)
    t = re.sub(r'<gallery.*?</gallery>', '', t, flags=re.S | re.I)
    t = re.sub(r'\|-\|.*?</tabber>', '', t, flags=re.S)
    t = re.sub(r'^\s*[^=\n<{|\[]{1,60}=\s*(?=<|$)', '', t, flags=re.M)
    t = re.sub(r'\{\{\s*#tag:tabber.*', '', t, flags=re.S)
    t = t.replace('|-|', '')
    t = drop_tables(t)
    for _ in range(8):
        n = re.subn(r'\{\{([^{}]*)\}\}', tmpl, t)
        t = n[0]
        if not n[1]: break
    t = re.sub(r'\{\{|\}\}', '', t).replace('\x01', '|')
    t = re.sub(r'\[\[(?:File|Image|Category):(?:[^\[\]]|\[\[[^\]]*\]\])*\]\]', '', t, flags=re.I)
    t = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r'\[https?://\S+\s+([^\]]+)\]', r'\1', t)
    t = re.sub(r'\[https?://\S+\]', '', t)
    t = re.sub(r'<\s*/?\s*br\s*/?\s*>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t)
    lines = []; L = None
    def close():
        nonlocal L
        if L: lines.append('</ul>' * L)
        L = None
    for raw in t.split('\n'):
        s = raw.strip()
        if not s: close(); continue
        if s.startswith('__') or s in ('|-|',): continue
        m = re.match(r'^(=+)\s*(.*?)\s*\1$', s)
        if m:
            close(); hn = m.group(2).strip(); lines.append('<h5>' + inline(HV.get(hn, hn)) + '</h5>'); continue
        m = re.match(r'^([*#]+)\s*(.*)$', s)
        if m:
            d = len(m.group(1))
            if L is None: lines.append('<ul>' * d); L = d
            elif d > L: lines.append('<ul>' * (d - L)); L = d
            elif d < L: lines.append('</ul>' * (L - d)); L = d
            if m.group(2): lines.append('<li>' + inline(m.group(2)) + '</li>')
            continue
        close()
        s = s.lstrip(':;').strip()
        if s: lines.append('<p>' + inline(s) + '</p>')
    close()
    h = ''.join(lines)
    h = re.sub(r'<ul></ul>', '', h)
    h = re.sub(r'(<h5>[^<]*</h5>)+(?=<h5>|$)', lambda m: m.group(0).split('</h5>')[-2] + '</h5>' if False else '', h)
    return h

HV = {'Active': 'Chủ động', 'Passive': 'Bị động', 'General': 'Tổng quan', 'Strategy': 'Chiến thuật', 'Weaponry': 'Vũ khí nên dùng', 'Dangers': 'Nguy hiểm', 'Weakness': 'Điểm yếu', 'Weaknesses': 'Điểm yếu', 'KO Strategy': 'Cách đánh ngất', 'Taming Food': 'Thức ăn để thuần', 'Preferred Food': 'Thức ăn ưa thích', 'Roles': 'Vai trò', 'Taming Strategy': 'Cách thuần', 'Taming Method': 'Phương pháp thuần', 'Breeding': 'Sinh sản', 'Carrying': 'Mang vác', 'Cloning': 'Nhân bản', 'Behavior': 'Tập tính', 'Appearance': 'Ngoại hình', 'Dossier': 'Hồ sơ', 'Lore': 'Cốt truyện', 'Riding': 'Cưỡi', 'Saddle': 'Yên', 'Controls': 'Điều khiển', 'Products': 'Sản phẩm', 'Harvesting': 'Thu hoạch', 'Imprinting': 'Imprint', 'Abilities': 'Kỹ năng'}
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"'''(.+?)'''", r'<b>\1</b>', s)
    s = re.sub(r"''(.+?)''", r'<i>\1</i>', s)
    return s.replace("'''", '').replace("''", '')

ORDER = [('Dossier', 'Hồ sơ'), ('Behavior', 'Tập tính'), ('Appearance', 'Ngoại hình'), ('Lore', 'Cốt truyện'),
         ('Abilities', 'Kỹ năng'), ('Combat', 'Chiến đấu'), ('Taming', 'Thuần hoá'), ('Utility', 'Công dụng'),
         ('Notes/Trivia', 'Ghi chú'), ('Notes', 'Ghi chú')]
if __name__ == '__main__':
    pages = {}
    for req, v in W.items():
        pg = v['page']
        if pg in pages: continue
        S = sections(v['text']); out = []
        for k, vi in ORDER:
            if k in S:
                h = conv(S[k])
                if len(re.sub('<[^>]+>', '', h)) > 20: out.append([vi, h])
        pages[pg] = out
    alias = {req: v['page'] for req, v in W.items() if req != v['page']}
    json.dump({'pages': pages, 'alias': alias}, open('/home/claude/wk/all.json', 'w'), ensure_ascii=False)
    print(len(pages), os.path.getsize('/home/claude/wk/all.json'))
    if len(sys.argv) > 1:
        for s in pages[sys.argv[1]]: print('=====', s[0]); print(s[1][:3000])
