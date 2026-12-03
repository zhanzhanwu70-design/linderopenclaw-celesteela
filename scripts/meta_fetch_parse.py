#!/usr/bin/env python3
"""通用 Limitless Meta 抓取＋解析（可指定 YYYYMMDD）。
用法: python3 scripts/meta_fetch_parse.py 20261202
產出: memory/ptcgp_raw_<D>_<KIND>.html 與 memory/ptcgp_meta_<D>_<KIND>.json
注意: Limitless 每日資料約 19:00-20:05 TPE 之間才翻版；在此之前抓到的會是前一日資料。
"""
import os, re, sys, time, json, urllib.request

DAY = sys.argv[1] if len(sys.argv) > 1 else time.strftime('%Y%m%d')
HDR = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36',
       'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8', 'Accept-Language': 'en-US,en;q=0.9'}
BASE = 'https://play.limitlesstcg.com/decks?game=pocket&format=standard'
TARGETS = [('std', BASE), ('std_comb', BASE + '&combine=1'), ('C1', BASE + '&set=C1'),
           ('C1_comb', BASE + '&set=C1&combine=1'), ('B4a', BASE + '&set=B4a')]

def fetch(url, path):
    for attempt in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=45)
            b = r.read().decode('utf-8', 'replace')
            open(path, 'w', encoding='utf-8').write(b)
            print(f'{path}  HTTP {r.status}  {len(b)} bytes')
            return b
        except Exception as e:
            print(f'{path} attempt{attempt+1} FAIL {str(e)[:90]}')
            time.sleep(3)
    raise SystemExit('fetch failed: ' + path)

def parse(h):
    out = []
    for m in re.finditer(r'<tr[^>]+data-share="([^"]+)"[^>]*data-winrate="([^"]+)"[^>]*>(.*?)</tr>', h, re.DOTALL):
        share = float(m.group(1)); row = m.group(3)
        tds = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
        if len(tds) < 6: continue
        nm = re.search(r'<a href="/decks/([^"?]+)[^"]*"[^>]*>([^<]+)</a>', tds[2])
        if not nm: continue
        dk = re.sub(r'<[^>]+>', '', tds[3]).strip()
        rec = re.sub(r'<[^>]+>', '', tds[5]).strip()
        parts = [int(x) for x in re.findall(r'\d+', rec)] if '-' in rec else [0, 0, 0]
        w, l, t = parts[0], parts[1], parts[2]; tot = w + l + t
        out.append({'name': nm.group(2).strip(), 'slug': nm.group(1), 'decks': int(dk) if dk.isdigit() else 0,
                    'share': round(share * 100, 4),
                    'w': w, 'l': l, 'd': t, 'n': tot,
                    'awr': round((w + 12) / (tot + 25) * 100, 2) if tot else 0,
                    'raw_wr': round(w / tot * 100, 2) if tot else 0})
    return out

def header(h):
    m = re.search(r'<p>(\d+)\s+tournaments,\s+(\d+)\s+players,.*?(\d+)\s+matches', h, re.DOTALL)
    return {'tournaments': int(m.group(1)), 'players': int(m.group(2)), 'matches': int(m.group(3))} if m else {}

for kind, url in TARGETS:
    raw_path = f'memory/ptcgp_raw_{DAY}_{kind}.html'
    h = fetch(url, raw_path)
    rows = parse(h); hd = header(h)
    dst = f'memory/ptcgp_meta_{DAY}_{kind}.json'
    json.dump({'header': hd, 'rows': rows}, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{dst}  rows={len(rows)}  total_share=%.2f' % sum(x['share'] for x in rows))
    time.sleep(1.2)

print('DONE ' + DAY)