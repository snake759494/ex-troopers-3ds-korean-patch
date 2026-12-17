import json, re
d = json.load(open('jp_text.json', encoding='utf-8'))
JP = re.compile('[぀-ヿ一-鿿＀-￯]')
order = ['title_jpn','extra_jpn','button_jpn','pause_menu_jpn','save_load_jpn','char_name_jpn','enemy_name_jpn','area_name_jpn','wep_jpn','items_jpn','mdata_jpn','mselect_jpn','status_menu_jpn','mstatus_jpn','shop_jpn','gsm_jpn','network_common_jpn','result_jpn','clear_jpn','credit_jpn','gallery_menu_jpn','gallery_movie_jpn','gallery_bgm_jpn','wiz_menu_jpn','base_uimsg_jpn','s_helpmsg_jpn','fp_msg_jpn','tutorial_jpn','tipsmsg_jpn','wizpedia_jpn','mail_jpn','hud_action_jpn','cutin_msg_jpn','mmsg_common_jpn','mmsg_free_jpn']
order += sorted(k for k in d if k.startswith('base_') and k.endswith('msg_jpn') and k != 'base_uimsg_jpn')
order += ['base_common_jpn', 'lpt_talk_event_jpn']
order += sorted(k for k in d if re.match(r'[kd]\d{4}_jpn', k))
order += ['lpt_hud_message_jpn']
order += [k for k in d if k not in order]
LATE = {'base_common_jpn': 1820, 'mdata_jpn': 999}   # v1.2까지 추출에서 빠졌던 구간 → 마지막 묶음(p20)
seen = set(); items = []; late = []
for f in order:
    for k, s in d[f][:LATE.get(f)]:
        if JP.search(s) and s not in seen:
            seen.add(s); items.append((f + ':' + k, s))
LIM = 20000; chunks = [[]]; n = 0
for it in items:
    if n > LIM: chunks.append([]); n = 0
    chunks[-1].append(it); n += len(it[1])
for f, n in LATE.items():
    for j, (k, s) in enumerate(d[f][n:], n):
        if JP.search(s) and not re.search('^[０-９Ａ-Ｚａ-ｚ－]+$', s) and s not in seen:
            seen.add(s); late.append(('%s:%d' % (f, j), s))
chunks.append(late)
for i, c in enumerate(chunks):
    json.dump([[k, s] for k, s in c], open('tr/p%02d_jp.json' % i, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(i, len(c), sum(len(s) for _, s in c), c[0][0])
