# -*- coding: utf-8 -*-
"""
行者无疆实践团 — 网站后端 & 管理后台
运行方式：python app.py
默认地址：http://localhost:5000
管理员页面：http://localhost:5000/admin
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_from_directory
import json, os
from functools import wraps

app = Flask(__name__, static_folder='.', static_url_path='')
app.secret_key = 'xingzhewujiang-secret-key-2025'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')

# ===================== 数据读写 =====================

def load_json(filename):
    path = os.path.join(DATA_DIR, filename)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_json(filename, data):
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_settings():
    s = load_json('settings.json')
    return {
        'username': s.get('admin_username', 'admin'),
        'password': s.get('admin_password', 'admin123')
    }

# ===================== 登录装饰器 =====================

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

# ===================== 前台路由（直接访问静态页面） =====================

@app.route('/')
def index():
    return send_from_directory(BASE_DIR, 'index.html')

@app.route('/favicon.ico')
def favicon():
    return '', 204

# ===================== API 路由（供前端动态加载数据） =====================
# 重要：API 路由必须定义在 catch-all 路由之前

@app.route('/api/team')
def api_team():
    return jsonify(load_json('team.json'))

@app.route('/api/practice')
def api_practice():
    return jsonify(load_json('practice.json'))

@app.route('/api/detail_pages')
def api_detail_pages():
    return jsonify(load_json('detail_pages.json'))

@app.route('/api/detail_page/<page_id>')
def api_detail_page(page_id):
    data = load_json('detail_pages.json')
    return jsonify(data.get(page_id, {}))

@app.route('/api/heritage')
def api_heritage():
    return jsonify(load_json('heritage.json'))

@app.route('/api/results')
def api_results():
    return jsonify(load_json('results.json'))

@app.route('/api/contact')
def api_contact():
    return jsonify(load_json('contact.json'))

@app.route('/api/news')
def api_news():
    return jsonify(load_json('news.json'))

@app.route('/api/wechat')
def api_wechat():
    return jsonify(load_json('wechat.json'))

# ===================== 管理员登录/登出 =====================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        settings = get_settings()
        if request.form['username'] == settings['username'] and request.form['password'] == settings['password']:
            session['logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        return render_template('admin/login.html', error='用户名或密码错误')
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('logged_in', None)
    return redirect(url_for('admin_login'))

# ===================== 管理员控制台 =====================

@app.route('/admin')
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    team = load_json('team.json')
    practice = load_json('practice.json')
    heritage = load_json('heritage.json')
    news = load_json('news.json')
    stats = {
        'team': len(team.get('members', [])),
        'practice': len(practice.get('locations', [])),
        'heritage': len(heritage.get('categories', [])),
        'news': len(news) if isinstance(news, list) else 0
    }
    return render_template('admin/dashboard.html', stats=stats)

# ===================== 团队介绍管理 =====================

@app.route('/admin/team', methods=['GET', 'POST'])
@login_required
def admin_team():
    data = load_json('team.json')
    if request.method == 'POST':
        data['description'] = request.form.get('description', '')
        data['motto'] = request.form.get('motto', '')
        for i in range(3):
            data['cards'][i]['title'] = request.form.get(f'card_title_{i}', '')
            data['cards'][i]['subtitle'] = request.form.get(f'card_sub_{i}', '')
            data['cards'][i]['content'] = request.form.get(f'card_desc_{i}', '')
            data['cards'][i]['image'] = request.form.get(f'card_image_{i}', '')
        for i in range(6):
            data['stats'][i]['num'] = request.form.get(f'stat_num_{i}', '')
            data['stats'][i]['label'] = request.form.get(f'stat_label_{i}', '')
        if 'timeline' in data:
            for i in range(len(data['timeline'])):
                data['timeline'][i]['date'] = request.form.get(f'tl_date_{i}', '')
                data['timeline'][i]['title'] = request.form.get(f'tl_title_{i}', '')
                data['timeline'][i]['desc'] = request.form.get(f'tl_desc_{i}', '')
                data['timeline'][i]['image'] = request.form.get(f'tl_image_{i}', '')
        save_json('team.json', data)
        return render_template('admin/team.html', data=data, msg='保存成功！')
    return render_template('admin/team.html', data=data)

@app.route('/admin/team/member/<int:idx>', methods=['GET', 'POST'])
@login_required
def admin_team_edit_member(idx):
    data = load_json('team.json')
    if idx >= len(data.get('members', [])):
        return redirect(url_for('admin_team'))
    if request.method == 'POST':
        data['members'][idx]['name'] = request.form.get('name', '')
        data['members'][idx]['role'] = request.form.get('role', '')
        data['members'][idx]['major'] = request.form.get('major', '')
        data['members'][idx]['desc'] = request.form.get('desc', '')
        data['members'][idx]['photo'] = request.form.get('photo', '')
        save_json('team.json', data)
        return redirect(url_for('admin_team'))
    return render_template('admin/member_edit.html', m=data['members'][idx], is_new=False)

@app.route('/admin/team/member/add', methods=['GET', 'POST'])
@login_required
def admin_team_add_member():
    data = load_json('team.json')
    if request.method == 'POST':
        new_member = {
            'name': request.form.get('name', ''),
            'role': request.form.get('role', ''),
            'major': request.form.get('major', ''),
            'desc': request.form.get('desc', ''),
            'photo': request.form.get('photo', '')
        }
        data.setdefault('members', []).append(new_member)
        save_json('team.json', data)
        return redirect(url_for('admin_team'))
    return render_template('admin/member_edit.html', m={'name':'','role':'','major':'','desc':'','photo':''}, is_new=True)

@app.route('/admin/team/delete_member/<int:idx>')
@login_required
def admin_team_delete_member(idx):
    data = load_json('team.json')
    if 0 <= idx < len(data['members']): data['members'].pop(idx); save_json('team.json', data)
    return redirect(url_for('admin_team'))

@app.route('/admin/team/add_timeline')
@login_required
def admin_team_add_timeline():
    data = load_json('team.json')
    data['timeline'].append({"date":"新日期","title":"新标题","desc":"描述","image":"images/placeholder.jpg"})
    save_json('team.json', data)
    return redirect(url_for('admin_team'))

@app.route('/admin/team/delete_timeline/<int:idx>')
@login_required
def admin_team_delete_timeline(idx):
    data = load_json('team.json')
    if 0 <= idx < len(data['timeline']): data['timeline'].pop(idx); save_json('team.json', data)
    return redirect(url_for('admin_team'))

# ===================== 实践活动管理 =====================

@app.route('/admin/practice', methods=['GET', 'POST'])
@login_required
def admin_practice():
    data = load_json('practice.json')
    if request.method == 'POST':
        for i in range(len(data['locations'])):
            data['locations'][i]['name'] = request.form.get(f'loc_name_{i}', '')
            data['locations'][i]['title'] = request.form.get(f'loc_title_{i}', '')
            data['locations'][i]['date'] = request.form.get(f'loc_date_{i}', '')
            data['locations'][i]['location'] = request.form.get(f'loc_location_{i}', '')
            data['locations'][i]['desc'] = request.form.get(f'loc_desc_{i}', '')
            data['locations'][i]['image'] = request.form.get(f'loc_image_{i}', '')
        for i in range(6):
            data['stats'][i]['num'] = request.form.get(f'stat_num_{i}', '')
        for i in range(3):
            data['methods'][i]['title'] = request.form.get(f'method_title_{i}', '')
            data['methods'][i]['desc'] = request.form.get(f'method_desc_{i}', '')
        if 'spots' in data:
            for i in range(len(data['spots'])):
                data['spots'][i]['name'] = request.form.get(f'spot_name_{i}', '')
                data['spots'][i]['title'] = request.form.get(f'spot_title_{i}', '')
                data['spots'][i]['desc'] = request.form.get(f'spot_desc_{i}', '')
                data['spots'][i]['image'] = request.form.get(f'spot_image_{i}', '')
        save_json('practice.json', data)
        return render_template('admin/practice.html', data=data, msg='保存成功！')
    return render_template('admin/practice.html', data=data)

@app.route('/admin/practice/add_location', methods=['GET'])
@login_required
def admin_practice_add_location():
    data = load_json('practice.json')
    idx = len(data['locations']) + 1
    page_id = f'location_{idx}'
    page_file = f'{page_id}.html'
    data['locations'].append({"id":page_id,"name":"新地点","title":"新标题","date":"2025年","location":"待定","page":page_file,"image":"images/placeholder.jpg","desc":"描述"})
    save_json('practice.json', data)

    # 同时添加到 detail_pages.json
    dp = load_json('detail_pages.json')
    dp[page_id] = {
        "title":"新标题","subtitle":"新地点","dates":"2025年","location":"待定","team_size":"","banner":"images/placeholder.jpg",
        "overview":[
            {"icon":"&#128220;","title":"调研主题","desc":"描述"},
            {"icon":"&#128101;","title":"走访人物","desc":"描述"},
            {"icon":"&#127912;","title":"调研成果","desc":"描述"}
        ],
        "days":[
            {"day":"D1","date":"第1天","tag":"","title":"","contents":[""],"images":[],"highlight":""},
            {"day":"D2","date":"第2天","tag":"","title":"","contents":[""],"images":[],"highlight":""},
            {"day":"D3","date":"第3天","tag":"","title":"","contents":[""],"images":[],"highlight":""}
        ]
    }
    save_json('detail_pages.json', dp)

    # 生成完整的详情页模板（与已有页面样式统一）
    template = """<!DOCTYPE html><html lang="zh-CN"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>'''+page_id+''' | 行者无疆</title>
<style>
:root{--b:#0d0d0f;--b2:#1a1a1e;--w:#f8f6f2;--w2:#f0ece6;--a:#c4492c;--ag:#3d7a5a;--t:#1a1a1c;--g2:#8a8580;--sh:0 8px 32px rgba(0,0,0,0.08);--sh2:0 16px 48px rgba(0,0,0,0.14);--r:16px;--rs:8px;--fs:'Inter','PingFang SC','Microsoft YaHei',sans-serif;--fs2:'STKaiti','KaiTi','Noto Serif SC',serif;--nh:72px;--mw:1200px}
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:var(--nh)}
body{font-family:var(--fs);color:var(--t);background:var(--w);line-height:1.7}
a{text-decoration:none;color:inherit}button{cursor:pointer;font-family:var(--fs)}
img{max-width:100%;display:block;height:auto}ul{list-style:none}::selection{background:var(--a);color:#fff}
.navbar{position:fixed;top:0;left:0;right:0;height:var(--nh);z-index:1000;transition:all 0.6s}
.navbar::before{content:'';position:absolute;inset:0;background:rgba(13,13,15,0.85);backdrop-filter:blur(20px) saturate(1.4);border-bottom:1px solid rgba(255,255,255,0.06);opacity:0;transition:opacity 0.6s}
.navbar.scrolled::before{opacity:1}
.navbar .in{position:relative;z-index:1;max-width:var(--mw);margin:0 auto;padding:0 32px;height:100%;display:flex;align-items:center;justify-content:space-between}
.nl{display:flex;align-items:center;gap:12px;color:#fff;font-family:var(--fs2);font-size:20px;letter-spacing:3px}
.nl .ic{width:34px;height:34px;border:1.5px solid var(--a);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;color:var(--a)}
.nlk{display:flex;gap:2px}
.nlk a{color:rgba(255,255,255,0.55);padding:8px 20px;border-radius:var(--rs);font-size:14px;letter-spacing:0.5px;transition:all 0.3s;position:relative}
.nlk a::after{content:'';position:absolute;bottom:4px;left:20px;right:20px;height:1.5px;background:var(--a);transform:scaleX(0);transform-origin:right;transition:transform 0.4s}
.nlk a:hover{color:rgba(255,255,255,0.9);background:rgba(255,255,255,0.05)}
.nlk a:hover::after{transform:scaleX(1);transform-origin:left}
.nlk a.active{color:#fff}.nlk a.active::after{transform:scaleX(1)}
.hm{display:none;flex-direction:column;gap:5px;padding:12px;margin:-8px;background:none;border:none;z-index:10}
.hm span{display:block;width:22px;height:1.5px;background:#fff;border-radius:2px;transition:all 0.4s}
.hm.active span:nth-child(1){transform:rotate(45deg) translate(5px,5px)}
.hm.active span:nth-child(2){opacity:0;transform:translateX(-8px)}
.hm.active span:nth-child(3){transform:rotate(-45deg) translate(5px,-5px)}
.ph{padding:calc(var(--nh) + 60px) 0 50px;background:linear-gradient(135deg,var(--b),var(--b2));text-align:center;position:relative;overflow:hidden}
.ph::before{content:'';position:absolute;inset:0;background:url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");pointer-events:none}
.ph::after{content:'';position:absolute;inset:0;background:url('images/placeholder.jpg') center/cover;opacity:0.08}
.ph .oc{position:relative;z-index:1}
.ph .bc{color:var(--g2);font-size:13px;margin-bottom:14px;letter-spacing:1px}
.ph .bc a{color:var(--g2)}.ph .bc a:hover{color:var(--a)}.ph .bc span{color:#fff}
.ph h1{font-family:var(--fs2);font-size:clamp(28px,3.5vw,40px);color:#fff;letter-spacing:5px;font-weight:400}
.ph .sub{color:rgba(255,255,255,0.4);font-size:13px;letter-spacing:3px;margin-top:8px}
.ph .mr{display:flex;justify-content:center;gap:24px;margin-top:14px;flex-wrap:wrap}
.ph .mr span{color:var(--g2);font-size:12px;letter-spacing:1px;display:flex;align-items:center;gap:5px}
.ct{max-width:var(--mw);margin:0 auto;padding:0 32px}
.sp{padding:70px 0}
.st{text-align:center;margin-bottom:44px}
.st .tg{display:inline-block;font-size:11px;letter-spacing:4px;color:var(--a);text-transform:uppercase;margin-bottom:8px;font-weight:500}
.st h2{font-family:var(--fs2);font-size:clamp(24px,3vw,32px);color:var(--b);letter-spacing:3px;font-weight:400}
.st h2::after{content:'';display:block;width:32px;height:1.5px;background:var(--a);margin:12px auto 0}
.st p{color:var(--g2);margin-top:8px;font-size:14px;max-width:480px;margin-left:auto;margin-right:auto}
.f{opacity:0;transform:translateY(24px);transition:all 0.8s cubic-bezier(0.22,1,0.36,1)}
.f.s{opacity:1;transform:translateY(0)}
.f-d1{transition-delay:0.1s}.f-d2{transition-delay:0.2s}.f-d3{transition-delay:0.3s}.f-d4{transition-delay:0.4s}
.bl{display:inline-flex;align-items:center;gap:5px;color:var(--g2);font-size:13px;letter-spacing:1px;margin-bottom:28px}
.bl:hover{color:var(--a)}
.og{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.oc{background:#fff;border-radius:var(--r);padding:24px 20px;text-align:center;box-shadow:var(--sh);transition:all 0.3s}
.oc:hover{transform:translateY(-3px);box-shadow:var(--sh2)}
.oc .oi{font-size:24px;margin-bottom:6px}.oc h4{font-family:var(--fs2);font-size:15px;color:var(--b);letter-spacing:1px;margin-bottom:4px}
.oc p{color:var(--g2);font-size:13px;line-height:1.7}
.jl{max-width:740px;margin:0 auto}
.jd{background:#fff;border-radius:var(--r);padding:28px 32px;margin-bottom:20px;box-shadow:var(--sh);border-left:3px solid var(--a);transition:all 0.3s}
.jd:hover{box-shadow:var(--sh2)}
.jd .dh{display:flex;align-items:center;gap:14px;margin-bottom:14px;flex-wrap:wrap}
.jd .db{width:40px;height:40px;border-radius:50%;background:linear-gradient(135deg,var(--a),#a83a20);display:flex;align-items:center;justify-content:center;color:#fff;font-family:var(--fs2);font-size:13px;flex-shrink:0}
.jd .dt{flex:1}.jd .dt h3{font-family:var(--fs2);font-size:17px;color:var(--b);letter-spacing:1px}
.jd .dt .dd{font-size:12px;color:var(--g2);letter-spacing:1px}
.jd .dg2{padding:3px 10px;border-radius:12px;font-size:11px;letter-spacing:1px;background:var(--w2);color:var(--a)}
.jd .dc p{color:var(--g2);font-size:14px;line-height:1.9;margin-bottom:10px}
.jd .di{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px;margin-top:14px}
.jd .di .ji{height:150px;border-radius:var(--rs);background-size:cover;background-position:center;width:100%}
.jd .hb{background:var(--w2);border-radius:var(--rs);padding:14px 18px;margin-top:12px;border-left:3px solid var(--ag)}
.jd .hb .hl2{font-size:11px;color:var(--ag);letter-spacing:1px;margin-bottom:3px}
.jd .hb p{font-size:13px;color:var(--g2);margin-bottom:0}
.jd .da{display:inline-flex;align-items:center;gap:6px;margin-top:10px;padding:8px 16px;background:var(--w2);border-radius:var(--rs);font-size:12px;color:var(--a);transition:all 0.3s}
.jd .da:hover{background:var(--a);color:#fff}
footer{background:var(--b);color:var(--g2);padding:52px 0 24px}
@media(max-width:768px){.ct{padding:0 20px}.sp{padding:48px 0}.jd{padding:22px 20px}.og{grid-template-columns:1fr}}
</style>
</head><body>
<nav class="navbar" id="nb"><div class="in">
<a href="index.html" class="nl"><span class="ic">行</span>行者无疆</a>
<div class="nlk" id="nl">
<a href="index.html">首页</a><a href="team.html">团队</a><a href="practice.html" class="active">实践</a><a href="heritage.html">非遗</a><a href="results.html">成果</a><a href="contact.html">联系</a>
</div>
<button class="hm" id="hm" aria-label="菜单"><span></span><span></span><span></span></button>
</div></nav>

<div class="ph"><div class="oc">
<div class="bc"><a href="index.html">首页</a> / <a href="practice.html">实践</a> / <span id="pageTitle">新地点</span></div>
<h1 id="pageH1">新标题</h1>
<p class="sub" id="pageSub">新地点</p>
<div class="mr"><span id="metaDates">&#128197;</span><span id="metaLoc">&#128205;</span><span id="metaTeam">&#128100;</span></div>
</div></div>

<section class="sp"><div class="ct">
<a href="practice.html" class="bl f">&larr; 返回实践</a>
<div class="st f"><span class="tg">Overview</span><h2>行程概览</h2></div>
<div class="og f" id="ovGrid"><div class="oc f-d1"><div class="oi">&#128220;</div><h4>调研主题</h4><p>待完善</p></div><div class="oc f-d2"><div class="oi">&#128101;</div><h4>走访人物</h4><p>待完善</p></div><div class="oc f-d3"><div class="oi">&#127912;</div><h4>调研成果</h4><p>待完善</p></div></div>
<div class="st f"><span class="tg">Journal</span><h2>每日记录</h2></div>
<div class="jl" id="jl"></div>
</div></section>

<footer><div class="ct">
<div class="fg" style="display:grid;grid-template-columns:2fr 1fr 1fr;gap:36px;margin-bottom:32px">
<div class="fb"><div class="fi" style="width:34px;height:34px;border:1.5px solid var(--a);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:12px;color:var(--a);margin-bottom:10px">行</div><h3 style="font-family:var(--fs2);font-size:16px;letter-spacing:2px;margin-bottom:6px;color:#fff;font-weight:400">行者无疆实践团</h3><p style="font-size:13px;color:var(--g2);line-height:1.8">以青春之足丈量华夏文脉，用青年视角记录非遗之美。</p></div>
<div class="fc"><h4 style="font-size:12px;letter-spacing:2px;margin-bottom:10px;color:#fff;font-weight:500">导航</h4><a href="index.html" style="display:block;font-size:12px;color:var(--g2);padding:3px 0">首页</a><a href="team.html" style="display:block;font-size:12px;color:var(--g2);padding:3px 0">团队</a><a href="practice.html" style="display:block;font-size:12px;color:var(--g2);padding:3px 0">实践</a><a href="contact.html" style="display:block;font-size:12px;color:var(--g2);padding:3px 0">联系</a></div>
<div class="fc"><h4 style="font-size:12px;letter-spacing:2px;margin-bottom:10px;color:#fff;font-weight:500">关注</h4><a style="display:block;font-size:12px;color:var(--g2);padding:3px 0">公众号：行者无疆实践团</a><a href="https://space.bilibili.com/383560973" target="_blank" style="display:block;font-size:12px;color:var(--g2);padding:3px 0">B站</a></div>
</div>
<div class="ft" style="border-top:1px solid rgba(255,255,255,0.04);padding-top:16px;display:flex;justify-content:space-between;font-size:12px;color:rgba(255,255,255,0.25)"><span>&copy; 2025-2026 行者无疆实践团</span></div>
</div></footer>
<button id="bt">&#8593;</button>

<script>
(function(){
document.getElementById('bt').addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});
var nb=document.getElementById('nb');window.addEventListener('scroll',function(){nb.classList.toggle('scrolled',window.scrollY>60)});
var h=document.getElementById('hm'),n=document.getElementById('nl');
if(h){h.addEventListener('click',function(){h.classList.toggle('active');n.classList.toggle('open')});
n.querySelectorAll('a').forEach(function(l){l.addEventListener('click',function(){h.classList.remove('active');n.classList.remove('open')})})}
var fe=document.querySelectorAll('.f');
if('IntersectionObserver'in window){var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('s');o.unobserve(e.target)}})},{threshold:0.12});fe.forEach(function(el){o.observe(el)})}
else fe.forEach(function(el){el.classList.add('s')});

fetch('/api/detail_page/__PAGE_ID__').then(function(r){return r.json()}).then(function(d){
if(!d)return;
if(d.title){document.getElementById('pageH1').textContent=d.title;document.getElementById('pageTitle').textContent=d.title;document.getElementById('pageSub').textContent=d.subtitle||''}
var mr=[document.getElementById('metaDates'),document.getElementById('metaLoc'),document.getElementById('metaTeam')];
if(mr[0]&&d.dates)mr[0].innerHTML='&#128197; '+d.dates;if(mr[1]&&d.location)mr[1].innerHTML='&#128205; '+d.location;if(mr[2]&&d.team_size)mr[2].innerHTML='&#128100; '+d.team_size;
var oc=document.querySelectorAll('.og .oc');if(d.overview)d.overview.forEach(function(o,i){if(oc[i]){oc[i].querySelector('h4').textContent=o.title;oc[i].querySelector('p').textContent=o.desc}});
var jl=document.getElementById('jl');if(jl&&d.days){jl.innerHTML='';
d.days.forEach(function(di){var dv=document.createElement('div');dv.className='jd f';
var im='';(di.images||[]).forEach(function(img){im+='<div class=ji style=background-image:url('+img+')></div>'});
var ex=im?'<div class="di">'+im+'</div>':'';var hl=di.highlight?'<div class="hb"><div class="hl2">&#128161; 笔记</div><p>'+di.highlight+'</p></div>':'';
var ar=di.article_url?'<a class=da href='+di.article_url+' target=_blank>'+(di.article_title||'公众号文章')+' &#8599;</a>':'';
var ps='';if(di.contents)di.contents.forEach(function(p){ps+='<p>'+p+'</p>'});
dv.innerHTML='<div class="dh"><div class="db">'+(di.day||'')+'</div><div class="dt"><h3>'+(di.title||'')+'</h3><div class="dd">'+(di.date||'')+'</div></div><span class="dg2">'+(di.tag||'')+'</span></div><div class="dc">'+ps+'</div>'+hl+ar+ex;jl.appendChild(dv)});
if('IntersectionObserver'in window){var o2=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('s');o2.unobserve(e.target)}})},{threshold:0.12});jl.querySelectorAll('.f').forEach(function(el){o2.observe(el)})}}
}).catch(function(e){console.error('API error:',e)});
})();
</script></body></html>"""
    template = template.replace('__PAGE_ID__', page_id)
    page_path = os.path.join(BASE_DIR, page_file)
    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(template)

    return redirect(url_for('admin_practice'))

@app.route('/admin/practice/delete_location/<int:idx>')
@login_required
def admin_practice_delete_location(idx):
    data = load_json('practice.json')
    if 0 <= idx < len(data['locations']):
        removed = data['locations'].pop(idx)
        save_json('practice.json', data)
        # 同时删除 detail_pages.json 中对应的数据
        if removed and 'id' in removed:
            dp = load_json('detail_pages.json')
            if removed['id'] in dp:
                del dp[removed['id']]
                save_json('detail_pages.json', dp)
    return redirect(url_for('admin_practice'))

@app.route('/admin/practice/add_spot', methods=['GET'])
@login_required
def admin_practice_add_spot():
    data = load_json('practice.json')
    data['spots'].append({"name":"新地点","title":"新标题","desc":"描述","image":"images/placeholder.jpg"})
    save_json('practice.json', data)
    return redirect(url_for('admin_practice'))

@app.route('/admin/practice/delete_spot/<int:idx>')
@login_required
def admin_practice_delete_spot(idx):
    data = load_json('practice.json')
    if 0 <= idx < len(data['spots']):
        data['spots'].pop(idx)
        save_json('practice.json', data)
    return redirect(url_for('admin_practice'))

@app.route('/admin/detail_editor/<page_id>', methods=['GET', 'POST'])
@login_required
def admin_detail_editor(page_id):
    data = load_json('detail_pages.json')
    if page_id not in data:
        return 'Page not found', 404
    # 过滤：只显示在 practice.json 中存在的详情页
    practice = load_json('practice.json')
    valid_ids = set(l['id'] for l in practice.get('locations', []))
    filtered_all = {k:v for k,v in data.items() if k in valid_ids}
    if request.method == 'POST':
        d = data[page_id]
        d['title'] = request.form.get('title', '')
        d['subtitle'] = request.form.get('subtitle', '')
        d['dates'] = request.form.get('dates', '')
        d['location'] = request.form.get('location', '')
        d['team_size'] = request.form.get('team_size', '')
        d['banner'] = request.form.get('banner', '')
        for i in range(3):
            d['overview'][i]['title'] = request.form.get(f'ov_title_{i}', '')
            d['overview'][i]['desc'] = request.form.get(f'ov_desc_{i}', '')
        if 'days' in d:
            for i in range(len(d['days'])):
                day = d['days'][i]
                day['day'] = request.form.get(f'day_badge_{i}', '')
                day['date'] = request.form.get(f'day_date_{i}', '')
                day['tag'] = request.form.get(f'day_tag_{i}', '')
                day['title'] = request.form.get(f'day_title_{i}', '')
                day['highlight'] = request.form.get(f'day_highlight_{i}', '')
                day['article_title'] = request.form.get(f'day_article_title_{i}', '')
                day['article_url'] = request.form.get(f'day_article_url_{i}', '')
                for j in range(len(day['contents'])):
                    day['contents'][j] = request.form.get(f'day_content_{i}_{j}', '')
                day['images'] = []
                for j in range(3):
                    img = request.form.get(f'day_image_{i}_{j}', '')
                    if img: day['images'].append(img)
        save_json('detail_pages.json', data)
        return render_template('admin/detail_editor.html', data=d, page_id=page_id, all_pages=filtered_all, msg='保存成功！')
    return render_template('admin/detail_editor.html', data=data[page_id], page_id=page_id, all_pages=filtered_all)

# ===================== 非遗调研管理 =====================

@app.route('/admin/heritage', methods=['GET', 'POST'])
@login_required
def admin_heritage():
    data = load_json('heritage.json')
    if request.method == 'POST':
        for i in range(len(data['categories'])):
            data['categories'][i]['title'] = request.form.get(f'cat_title_{i}', '')
            data['categories'][i]['en_title'] = request.form.get(f'cat_en_{i}', '')
            data['categories'][i]['desc'] = request.form.get(f'cat_desc_{i}', '')
            for j in range(len(data['categories'][i]['items'])):
                val = request.form.get(f'cat_item_{i}_{j}', '')
                if val:
                    data['categories'][i]['items'][j] = val
        for i in range(len(data['quotes'])):
            data['quotes'][i]['text'] = request.form.get(f'quote_text_{i}', '')
            data['quotes'][i]['author'] = request.form.get(f'quote_author_{i}', '')
            data['quotes'][i]['from'] = request.form.get(f'quote_from_{i}', '')
        for i in range(6):
            data['stats'][i]['num'] = request.form.get(f'stat_num_{i}', '')
        if 'extra_items' in data:
            for i in range(len(data['extra_items'])):
                data['extra_items'][i]['title'] = request.form.get(f'extra_title_{i}', '')
                data['extra_items'][i]['location'] = request.form.get(f'extra_loc_{i}', '')
                data['extra_items'][i]['desc'] = request.form.get(f'extra_desc_{i}', '')
                data['extra_items'][i]['image'] = request.form.get(f'extra_image_{i}', '')
        if 'reports' in data:
            for i in range(len(data['reports'])):
                data['reports'][i]['id'] = request.form.get(f'rp_id_{i}', '')
                data['reports'][i]['title'] = request.form.get(f'rp_title_{i}', '')
                data['reports'][i]['date'] = request.form.get(f'rp_date_{i}', '')
                data['reports'][i]['summary'] = request.form.get(f'rp_summary_{i}', '')
                data['reports'][i]['cover'] = request.form.get(f'rp_cover_{i}', '')
                data['reports'][i]['pdf'] = request.form.get(f'rp_pdf_{i}', '')
                data['reports'][i]['full_content'] = request.form.get(f'rp_full_{i}', '')
                rid = data['reports'][i].get('id', '')
                data['reports'][i]['page'] = f'/report/{rid}' if rid else data['reports'][i].get('page', '')
                sections = []
                for si in range(3):
                    h = request.form.get(f'rp_sec_title_{i}_{si}', '').strip()
                    c = request.form.get(f'rp_sec_content_{i}_{si}', '').strip()
                    if h and c:
                        sections.append({'heading': h, 'content': c})
                data['reports'][i]['sections'] = sections
                html_parts = []
                for s in sections:
                    html_parts.append(f'<h3>{s["heading"]}</h3>')
                    for para in s['content'].split('\n'):
                        para = para.strip()
                        if para:
                            html_parts.append(f'<p>{para}</p>')
                data['reports'][i]['content'] = ''.join(html_parts)
        save_json('heritage.json', data)
        return render_template('admin/heritage.html', data=data, msg='保存成功！')
    return render_template('admin/heritage.html', data=data)

@app.route('/admin/heritage/add_category', methods=['GET'])
@login_required
def admin_heritage_add_category():
    data = load_json('heritage.json')
    data['categories'].append({"id":"new","num":"0"+str(len(data['categories'])+1),"title":"新类别","en_title":"NEW","desc":"描述","items":["项目1","项目2","项目3","项目4"]})
    save_json('heritage.json', data)
    return redirect(url_for('admin_heritage'))

@app.route('/admin/heritage/delete_category/<int:idx>')
@login_required
def admin_heritage_delete_category(idx):
    data = load_json('heritage.json')
    if 0 <= idx < len(data['categories']): data['categories'].pop(idx); save_json('heritage.json', data)
    return redirect(url_for('admin_heritage'))

@app.route('/admin/heritage/add_quote', methods=['GET','POST'])
@login_required
def admin_heritage_add_quote():
    data = load_json('heritage.json')
    data['quotes'].append({"text":"新语录内容","author":"传承人","from":"地点"})
    save_json('heritage.json', data)
    return redirect(url_for('admin_heritage'))

@app.route('/admin/heritage/delete_quote/<int:idx>')
@login_required
def admin_heritage_delete_quote(idx):
    data = load_json('heritage.json')
    if 0 <= idx < len(data['quotes']): data['quotes'].pop(idx); save_json('heritage.json', data)
    return redirect(url_for('admin_heritage'))

@app.route('/admin/heritage/add_extra', methods=['GET'])
@login_required
def admin_heritage_add_extra():
    data = load_json('heritage.json')
    data['extra_items'].append({"title":"新项目","location":"地点","desc":"描述","image":"images/placeholder.jpg"})
    save_json('heritage.json', data)
    return redirect(url_for('admin_heritage'))

@app.route('/admin/heritage/delete_extra/<int:idx>')
@login_required
def admin_heritage_delete_extra(idx):
    data = load_json('heritage.json')
    if 0 <= idx < len(data['extra_items']): data['extra_items'].pop(idx); save_json('heritage.json', data)
    return redirect(url_for('admin_heritage'))

@app.route('/admin/heritage/add_report', methods=['GET'])
@login_required
def admin_heritage_add_report():
    data = load_json('heritage.json')
    idx = len(data['reports']) + 1
    data['reports'].append({
        "id": f"report_{idx}",
        "title": "新报告标题",
        "date": "2025年",
        "summary": "摘要",
        "cover": "images/heritage1_600x450.jpg",
        "page": f"/report/report_{idx}",
        "pdf": "",
        "sections": [
            {"heading": "调研背景", "content": "内容"},
            {"heading": "主要发现", "content": "内容"},
            {"heading": "对策建议", "content": "内容"}
        ],
        "content": ""
    })
    save_json('heritage.json', data)
    return redirect(url_for('admin_heritage'))

@app.route('/admin/heritage/delete_report/<int:idx>')
@login_required
def admin_heritage_delete_report(idx):
    data = load_json('heritage.json')
    if 0 <= idx < len(data['reports']): data['reports'].pop(idx); save_json('heritage.json', data)
    return redirect(url_for('admin_heritage'))

# ===================== 成果展示管理 =====================

@app.route('/admin/results', methods=['GET', 'POST'])
@login_required
def admin_results():
    data = load_json('results.json')
    if request.method == 'POST':
        for i in range(6):
            data['stats'][i]['num'] = request.form.get(f'stat_num_{i}', '')
        for i in range(len(data['awards'])):
            data['awards'][i]['title'] = request.form.get(f'award_title_{i}', '')
            data['awards'][i]['from'] = request.form.get(f'award_from_{i}', '')
            data['awards'][i]['desc'] = request.form.get(f'award_desc_{i}', '')
            data['awards'][i]['photo'] = request.form.get(f'award_photo_{i}', '')
        for i in range(len(data['media'])):
            data['media'][i]['title'] = request.form.get(f'media_title_{i}', '')
            data['media'][i]['desc'] = request.form.get(f'media_desc_{i}', '')
            data['media'][i]['source'] = request.form.get(f'media_source_{i}', '')
            data['media'][i]['url'] = request.form.get(f'media_url_{i}', '')
            data['media'][i]['image'] = request.form.get(f'media_image_{i}', '')
        if 'galleries' in data:
            if 'photos' in data['galleries']:
                for i in range(len(data['galleries']['photos'])):
                    data['galleries']['photos'][i]['src'] = request.form.get(f'photo_src_{i}', '')
                    data['galleries']['photos'][i]['label'] = request.form.get(f'photo_label_{i}', '')
            if 'works' in data['galleries']:
                for i in range(len(data['galleries']['works'])):
                    data['galleries']['works'][i]['title'] = request.form.get(f'work_title_{i}', '')
                    data['galleries']['works'][i]['desc'] = request.form.get(f'work_desc_{i}', '')
                    data['galleries']['works'][i]['image'] = request.form.get(f'work_image_{i}', '')
                    data['galleries']['works'][i]['url'] = request.form.get(f'work_url_{i}', '')
        bvid = request.form.get('video_bvid', '')
        if bvid:
            data['galleries']['video_bvid'] = bvid
        if 'galleries' in data and 'reports' in data['galleries']:
            for i in range(len(data['galleries']['reports'])):
                data['galleries']['reports'][i]['id'] = request.form.get(f'rp_id_{i}', '')
                data['galleries']['reports'][i]['title'] = request.form.get(f'rp_title_{i}', '')
                data['galleries']['reports'][i]['date'] = request.form.get(f'rp_date_{i}', '')
                data['galleries']['reports'][i]['summary'] = request.form.get(f'rp_summary_{i}', '')
                data['galleries']['reports'][i]['cover'] = request.form.get(f'rp_cover_{i}', '')
                data['galleries']['reports'][i]['pdf'] = request.form.get(f'rp_pdf_{i}', '')
                sections = []
                for si in range(3):
                    h = request.form.get(f'rp_sec_title_{i}_{si}', '').strip()
                    c = request.form.get(f'rp_sec_content_{i}_{si}', '').strip()
                    if h and c:
                        sections.append({'heading': h, 'content': c})
                data['galleries']['reports'][i]['sections'] = sections
                html_parts = []
                for s in sections:
                    html_parts.append(f'<h3>{s["heading"]}</h3>')
                    for para in s['content'].split('\n'):
                        para = para.strip()
                        if para:
                            html_parts.append(f'<p>{para}</p>')
                data['galleries']['reports'][i]['content'] = ''.join(html_parts)
        save_json('results.json', data)
        return render_template('admin/results.html', data=data, msg='保存成功！')
    return render_template('admin/results.html', data=data)

@app.route('/admin/results/add_award', methods=['GET'])
@login_required
def admin_results_add_award():
    data = load_json('results.json')
    data['awards'].append({"title":"新奖项","from":"来源 · 年份","desc":"描述"})
    save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/delete_award/<int:idx>')
@login_required
def admin_results_delete_award(idx):
    data = load_json('results.json')
    if 0 <= idx < len(data['awards']): data['awards'].pop(idx); save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/add_media', methods=['GET'])
@login_required
def admin_results_add_media():
    data = load_json('results.json')
    data['media'].append({"title":"新报道标题","desc":"描述","source":"来源 · 时间"})
    save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/delete_media/<int:idx>')
@login_required
def admin_results_delete_media(idx):
    data = load_json('results.json')
    if 0 <= idx < len(data['media']): data['media'].pop(idx); save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/add_report', methods=['GET'])
@login_required
def admin_results_add_report():
    data = load_json('results.json')
    idx = len(data['galleries']['reports']) + 1
    data['galleries']['reports'].append({
        "id": f"rpt_{idx}",
        "title": "新报告标题",
        "date": "2025年",
        "summary": "摘要",
        "cover": "images/heritage1_600x450.jpg",
        "page": f"/report/rpt_{idx}",
        "pdf": "",
        "sections": [
            {"heading": "调研概况", "content": "内容"},
            {"heading": "主要发现", "content": "内容"},
            {"heading": "对策建议", "content": "内容"}
        ],
        "content": ""
    })
    save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/delete_report/<int:idx>')
@login_required
def admin_results_delete_report(idx):
    data = load_json('results.json')
    if 0 <= idx < len(data['galleries']['reports']): data['galleries']['reports'].pop(idx); save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/add_photo', methods=['GET'])
@login_required
def admin_results_add_photo():
    data = load_json('results.json')
    data['galleries']['photos'].append({"src":"images/placeholder.jpg","label":"新照片"})
    save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/delete_photo/<int:idx>')
@login_required
def admin_results_delete_photo(idx):
    data = load_json('results.json')
    if 0 <= idx < len(data['galleries']['photos']): data['galleries']['photos'].pop(idx); save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/add_work', methods=['GET'])
@login_required
def admin_results_add_work():
    data = load_json('results.json')
    data['galleries']['works'].append({"title":"新文创","desc":"描述","image":"","url":""})
    save_json('results.json', data)
    return redirect(url_for('admin_results'))

@app.route('/admin/results/delete_work/<int:idx>')
@login_required
def admin_results_delete_work(idx):
    data = load_json('results.json')
    if 0 <= idx < len(data['galleries']['works']): data['galleries']['works'].pop(idx); save_json('results.json', data)
    return redirect(url_for('admin_results'))

# ===================== 联系信息管理 =====================

@app.route('/admin/contact', methods=['GET', 'POST'])
@login_required
def admin_contact():
    data = load_json('contact.json')
    if request.method == 'POST':
        for key in ['email', 'phone', 'address', 'wechat_name', 'douyin_url', 'bilibili_url']:
            data[key] = request.form.get(key, '')
        for i in range(len(data['faq'])):
            data['faq'][i]['question'] = request.form.get(f'faq_q_{i}', '')
            data['faq'][i]['answer'] = request.form.get(f'faq_a_{i}', '')
        save_json('contact.json', data)
        return render_template('admin/contact.html', data=data, msg='保存成功！')
    return render_template('admin/contact.html', data=data)

# ===================== 最新动态管理 =====================

@app.route('/admin/news', methods=['GET', 'POST'])
@login_required
def admin_news():
    news = load_json('news.json')
    if not isinstance(news, list):
        news = []
    if request.method == 'POST':
        for i in range(len(news)):
            news[i]['date'] = request.form.get(f'news_date_{i}', '')
            news[i]['title'] = request.form.get(f'news_title_{i}', '')
            news[i]['desc'] = request.form.get(f'news_desc_{i}', '')
            news[i]['image'] = request.form.get(f'news_image_{i}', '')
        # 添加新条目
        new_title = request.form.get('new_title', '').strip()
        if new_title:
            news.append({
                'date': request.form.get('new_date', ''),
                'title': new_title,
                'desc': request.form.get('new_desc', ''),
                'image': request.form.get('new_image', '')
            })
        save_json('news.json', news)
        return render_template('admin/news.html', news=news, msg='保存成功！')
    return render_template('admin/news.html', news=news)

@app.route('/admin/news/delete/<int:idx>')
@login_required
def admin_news_delete(idx):
    news = load_json('news.json')
    if not isinstance(news, list):
        news = []
    if 0 <= idx < len(news):
        news.pop(idx)
        save_json('news.json', news)
    return redirect(url_for('admin_news'))

# ===================== 公众号文章管理 =====================

@app.route('/admin/wechat', methods=['GET', 'POST'])
@login_required
def admin_wechat():
    articles = load_json('wechat.json')
    if not isinstance(articles, list):
        articles = []
    if request.method == 'POST':
        for i in range(len(articles)):
            articles[i]['title'] = request.form.get(f'art_title_{i}', '')
            articles[i]['date'] = request.form.get(f'art_date_{i}', '')
            articles[i]['summary'] = request.form.get(f'art_summary_{i}', '')
            articles[i]['url'] = request.form.get(f'art_url_{i}', '')
            articles[i]['image'] = request.form.get(f'art_image_{i}', '')
        save_json('wechat.json', articles)
        return render_template('admin/wechat.html', articles=articles, msg='保存成功！')
    return render_template('admin/wechat.html', articles=articles)

@app.route('/admin/wechat/add', methods=['GET'])
@login_required
def admin_wechat_add():
    articles = load_json('wechat.json')
    if not isinstance(articles, list):
        articles = []
    articles.append({'title': '新文章标题', 'date': '', 'summary': '', 'url': '', 'image': ''})
    save_json('wechat.json', articles)
    return redirect(url_for('admin_wechat'))

@app.route('/admin/wechat/delete/<int:idx>')
@login_required
def admin_wechat_delete(idx):
    articles = load_json('wechat.json')
    if not isinstance(articles, list):
        articles = []
    if 0 <= idx < len(articles):
        articles.pop(idx)
        save_json('wechat.json', articles)
    return redirect(url_for('admin_wechat'))

# ===================== 文件上传 =====================

@app.route('/admin/upload', methods=['GET', 'POST'])
@login_required
def admin_upload():
    msg = ''
    uploaded_file = ''
    if request.method == 'POST':
        if 'file' not in request.files:
            msg = '没有选择文件'
        else:
            f = request.files['file']
            if f.filename == '':
                msg = '没有选择文件'
            else:
                # 安全处理文件名
                import re, time
                ext = os.path.splitext(f.filename)[1].lower()
                if ext not in ['.jpg','.jpeg','.png','.gif','.webp','.svg','.ico']:
                    msg = '不支持的图片格式'
                else:
                    safe_name = re.sub(r'[^a-zA-Z0-9_-]', '', os.path.splitext(f.filename)[0])[:30]
                    new_name = f"{safe_name}_{int(time.time())}{ext}"
                    save_path = os.path.join(BASE_DIR, 'images', new_name)
                    os.makedirs(os.path.join(BASE_DIR, 'images'), exist_ok=True)
                    f.save(save_path)
                    uploaded_file = f"images/{new_name}"
                    msg = '上传成功！'
    return render_template('admin/upload.html', msg=msg, uploaded_file=uploaded_file)

@app.route('/admin/upload/ajax', methods=['POST'])
@login_required
def admin_upload_ajax():
    if 'file' not in request.files:
        return jsonify({'error': 'No file'}), 400
    f = request.files['file']
    if f.filename == '':
        return jsonify({'error': 'No file'}), 400
    import re, time
    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in ['.jpg','.jpeg','.png','.gif','.webp','.svg','.pdf']:
        return jsonify({'error': 'Unsupported format'}), 400
    safe_name = re.sub(r'[^a-zA-Z0-9_-]', '', os.path.splitext(f.filename)[0])[:30]
    new_name = f"{safe_name}_{int(time.time())}{ext}"
    if ext == '.pdf':
        save_dir = os.path.join(BASE_DIR, 'pdfs')
        url_prefix = 'pdfs'
    else:
        save_dir = os.path.join(BASE_DIR, 'images')
        url_prefix = 'images'
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, new_name)
    f.save(save_path)
    return jsonify({'path': f"{url_prefix}/{new_name}"})

# ===================== 备份与回档 =====================

import zipfile, re
from datetime import datetime

BACKUP_DIR = os.path.join(BASE_DIR, 'backups')

def get_backup_list():
    """获取备份列表，按时间倒序排列"""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    backups = []
    for f in sorted(os.listdir(BACKUP_DIR), reverse=True):
        if not f.endswith('.zip'):
            continue
        path = os.path.join(BACKUP_DIR, f)
        if not os.path.isfile(path):
            continue
        size = os.path.getsize(path)
        match = re.match(r'backup_(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2})\.zip', f)
        if match:
            create_time = f"{match.group(1)}-{match.group(2)}-{match.group(3)} {match.group(4)}:{match.group(5)}:{match.group(6)}"
        else:
            create_time = datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d %H:%M:%S')
        backups.append({'name': f, 'size': format_size(size), 'time': create_time})
    return backups

def format_size(bytes_val):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_val < 1024:
            return f"{bytes_val:.1f}{unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f}TB"

@app.route('/admin/backup', methods=['GET'])
@login_required
def admin_backup():
    """备份管理首页"""
    return render_template('admin/backup.html', backups=get_backup_list())

@app.route('/admin/backup/create', methods=['POST'])
@login_required
def admin_backup_create():
    """创建新备份，打包 data/ images/ picture/ *.html app.py"""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_name = f"backup_{timestamp}.zip"
    zip_path = os.path.join(BACKUP_DIR, backup_name)

    msg_type = ''
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            # 备份 data/ 目录
            data_dir = os.path.join(BASE_DIR, 'data')
            if os.path.exists(data_dir):
                for root, dirs, files in os.walk(data_dir):
                    for f in files:
                        fp = os.path.join(root, f)
                        zf.write(fp, os.path.relpath(fp, BASE_DIR))

            # 备份 images/ 目录
            images_dir = os.path.join(BASE_DIR, 'images')
            if os.path.exists(images_dir):
                for root, dirs, files in os.walk(images_dir):
                    for f in files:
                        fp = os.path.join(root, f)
                        zf.write(fp, os.path.relpath(fp, BASE_DIR))

            # 备份 picture/ 目录
            picture_dir = os.path.join(BASE_DIR, 'picture')
            if os.path.exists(picture_dir):
                for root, dirs, files in os.walk(picture_dir):
                    for f in files:
                        fp = os.path.join(root, f)
                        zf.write(fp, os.path.relpath(fp, BASE_DIR))

            # 备份根目录 .html 文件
            for f in os.listdir(BASE_DIR):
                if f.endswith('.html'):
                    zf.write(os.path.join(BASE_DIR, f), f)

            # 备份 app.py
            app_py = os.path.join(BASE_DIR, 'app.py')
            if os.path.exists(app_py):
                zf.write(app_py, 'app.py')

        msg = f'备份 "{backup_name}" 创建成功！'
    except Exception as e:
        msg = f'备份创建失败：{str(e)}'
        msg_type = 'error'

    return render_template('admin/backup.html', backups=get_backup_list(), msg=msg, msg_type=msg_type)

@app.route('/admin/backup/restore/<backup_name>', methods=['POST'])
@login_required
def admin_backup_restore(backup_name):
    """从指定备份恢复 —— 覆盖当前 data/ images/ picture/ *.html app.py"""
    if '..' in backup_name or backup_name.startswith('/'):
        return redirect(url_for('admin_backup'))
    zip_path = os.path.join(BACKUP_DIR, backup_name)
    if not os.path.exists(zip_path):
        return render_template('admin/backup.html', backups=get_backup_list(),
                               msg='备份文件不存在', msg_type='error')
    msg_type = ''
    try:
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(BASE_DIR)
        msg = f'已从 "{backup_name}" 恢复所有文件！'
    except Exception as e:
        msg = f'恢复失败：{str(e)}'
        msg_type = 'error'
    return render_template('admin/backup.html', backups=get_backup_list(), msg=msg, msg_type=msg_type)

@app.route('/admin/backup/delete/<backup_name>')
@login_required
def admin_backup_delete(backup_name):
    """删除指定备份文件"""
    if '..' in backup_name or backup_name.startswith('/'):
        return redirect(url_for('admin_backup'))
    zip_path = os.path.join(BACKUP_DIR, backup_name)
    if os.path.exists(zip_path) and zip_path.endswith('.zip'):
        os.remove(zip_path)
        msg = f'备份 "{backup_name}" 已删除'
    else:
        msg = '备份文件不存在'
    return render_template('admin/backup.html', backups=get_backup_list(), msg=msg, msg_type='')


# ===================== 详情页编辑器 =====================

@app.route('/admin/edit_page', methods=['GET', 'POST'])
@login_required
def admin_edit_page():
    filename = request.args.get('filename', '')
    if not filename or '..' in filename or not filename.endswith('.html'):
        return 'Invalid filename', 400
    filepath = os.path.join(BASE_DIR, filename)
    if not os.path.exists(filepath):
        return 'Page not found', 404
    if request.method == 'POST':
        content = request.form.get('content', '')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return render_template('admin/edit_page.html', filename=filename, content=content, msg='保存成功！')
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    return render_template('admin/edit_page.html', filename=filename, content=content)

# ===================== 报告详情页 =====================

@app.route('/report/<report_id>')
def report_view(report_id):
    """渲染调研报告详情页，支持从 heritage.json 中查找，兼容旧版 report_id"""
    data = load_json('heritage.json')
    report = None
    for r in data.get('reports', []):
        if r.get('id') == report_id or r.get('id') == f'report_{report_id}' or r.get('page', '').endswith(f'/{report_id}'):
            report = r
            break
    if not report:
        return redirect('/heritage.html')
    return render_template('report_view.html', r=report)

# ===================== PDF 文件服务 =====================

@app.route('/pdfs/<path:filename>')
def serve_pdf(filename):
    if '..' in filename:
        return 'Forbidden', 403
    pdf_dir = os.path.join(BASE_DIR, 'pdfs')
    filepath = os.path.join(pdf_dir, filename)
    if os.path.exists(filepath):
        resp = send_from_directory(pdf_dir, filename)
        # 禁止浏览器直接打开下载 - 仅内联显示
        resp.headers['Content-Disposition'] = 'inline'
        resp.headers['X-Content-Type-Options'] = 'nosniff'
        return resp
    return 'PDF not found', 404

# ===================== 服务器端渲染页面（嵌入数据，消除闪烁） =====================

def inject_page_data(html, page_name):
    """读取页面所需的数据嵌入 HTML，并添加预渲染脚本"""
    data_map = {
        'index':   {'team': 'team.json', 'practice': 'practice.json', 'heritage': 'heritage.json', 'results': 'results.json', 'news': 'news.json', 'wechat': 'wechat.json', 'contact': 'contact.json'},
        'team':    {'team': 'team.json'},
        'practice':{'practice': 'practice.json'},
        'heritage':{'heritage': 'heritage.json'},
        'results': {'results': 'results.json'},
        'contact': {'contact': 'contact.json'},
    }
    keys = data_map.get(page_name, {})
    if not keys:
        return html
    parts = []
    for k, fname in keys.items():
        d = load_json(fname)
        parts.append(f'"{k}":{json.dumps(d, ensure_ascii=False)}')
    data_script = f'<script>window._pageData={{{",".join(parts)}}}</script>\n'
    # 预渲染脚本：在 DOM 解析完成后立即用 _pageData 填充容器
    prerender = '''<script>
(function(){var d=window._pageData;if(!d)return;
function qs(s){return document.querySelector(s)}
function qsa(s){return document.querySelectorAll(s)}
function ge(i){return document.getElementById(i)}
// 团队
if(d.team){
  var desc=qs('.st p');if(desc&&d.team.description)desc.textContent=d.team.description;
  var cards=qsa('.tc');if(d.team.cards)d.team.cards.forEach(function(c,i){if(cards[i]){cards[i].querySelector('h3').textContent=c.title;cards[i].querySelector('.sb').textContent=c.subtitle;cards[i].querySelector('p').textContent=c.content;var ci=cards[i].querySelector('.ic img');if(ci&&c.image)ci.src=c.image}});
  var mt=qs('.tm blockquote');if(mt&&d.team.motto)mt.textContent=d.team.motto;
  var mg=ge('mg');if(mg&&d.team.members){mg.innerHTML='';d.team.members.forEach(function(m,i){var div=document.createElement('div');div.className='mc f f-d'+(i%5+1);var star=i===0?'<span class="bdg">★</span>':'';var av=m.photo?'<img src="'+m.photo+'" alt="'+m.name+'">':'<span class="init">'+m.name.charAt(0)+'</span>';div.innerHTML='<div class="av">'+av+star+'</div><h4>'+m.name+'</h4><div class="rl">'+(m.role||'')+'</div><div class="mj">'+(m.major||'')+'</div><p>'+(m.desc||'')+'</p>';mg.appendChild(div)});mg.style.display=''};
  var si=qsa('#sg .si');if(d.team.stats)d.team.stats.forEach(function(s,i){if(si[i]){si[i].querySelector('.num').innerHTML=s.num;si[i].querySelector('.lb').textContent=s.label}});var sg=ge('sg');if(sg)sg.style.display='';
  var tl=qs('.tl');if(tl&&d.team.timeline){tl.innerHTML='';d.team.timeline.forEach(function(t,i){var div=document.createElement('div');div.className='ti f';div.innerHTML='<div class="td"><div class="tm">'+t.date+'</div></div><div class="tc"><div class="tt"><h4>'+t.title+'</h4><p>'+(t.desc||'')+'</p></div><div class="timg" style="background-image:url('+(t.image||'')+')"></div></div>';tl.appendChild(div)});tl.style.display=''};
}
// 实践
if(d.practice){var pg=ge('pg');if(pg&&d.practice.locations&&d.practice.locations.length){pg.innerHTML='';pg.style.display='';d.practice.locations.forEach(function(l,i){var a=document.createElement('a');a.className='pc f f-d'+(i%4+1);a.href=l.page||'#';a.innerHTML='<div class="pi" style="background-image:url('+(l.image||'')+')"><span class="tag">'+l.name+'</span><div class="ov"></div></div><div class="bd"><h3>'+l.title+'</h3><div class="meta"><span>&#128197; '+(l.date||'')+'</span><span>&#128205; '+(l.location||'')+'</span></div><p>'+(l.desc||'')+'</p></div>';pg.appendChild(a)})}}
// 非遗
if(d.heritage){var hg=ge('hg');if(hg&&d.heritage.categories){hg.innerHTML='';hg.style.display='';d.heritage.categories.forEach(function(c,i){var div=document.createElement('div');div.className='hc f f-d'+(i+1);var lis='';if(c.items)c.items.forEach(function(it){lis+='<li>'+it+'</li>'});div.innerHTML='<div class="num">0'+(i+1)+'</div><h3>'+c.title+'</h3><div class="hl">'+(c.en_title||'')+'</div><p>'+c.desc+'</p><ul>'+lis+'</ul>';hg.appendChild(div)})}}
if(d.heritage){var qg=ge('qg');if(qg&&d.heritage.quotes){qg.innerHTML='';d.heritage.quotes.forEach(function(q,i){var div=document.createElement('div');div.className='qc f f-d'+(i%4+1);div.innerHTML='<div class="qi">&#8220;</div><p>"'+q.text+'"</p><div class="au">—— '+q.author+' <span>· '+q.from+'</span></div>';qg.appendChild(div)})}}
if(d.heritage){var rg=ge('rg');if(rg&&d.heritage.reports){rg.innerHTML='';window._reports={};d.heritage.reports.forEach(function(r,i){window._reports[r.id]=r;var div=document.createElement('div');div.className='rc f f-d'+(i%3+1);var bg=r.cover||'';div.innerHTML='<div class="ri" style="background-image:url('+bg+')"><div class="rd">'+(r.date||'')+'</div></div><div class="rb"><h4>'+r.title+'</h4><div class="rl2">调研报告</div><p>'+(r.summary||'')+'</p></div>';rg.appendChild(div)})}}
// 成果
if(d.results&&d.results.galleries){
  if(d.results.galleries.photos){var gp=ge('gp');if(gp){gp.innerHTML='';d.results.galleries.photos.forEach(function(p,i){var div=document.createElement('div');div.className='gi';div.innerHTML='<img src="'+p.src+'" alt="" loading="lazy"><div class="ov"><span>'+p.label+'</span></div>';gp.appendChild(div)})}}
  if(d.results.galleries.works){var gw=ge('gw');if(gw){gw.innerHTML='';d.results.galleries.works.forEach(function(w,i){var el=document.createElement('div');el.className='gi';if(w.image){el.innerHTML='<img src="'+w.image+'" alt="" loading="lazy"><div class="ov"><span>'+w.title+'</span></div>'}else{el.style.background='linear-gradient(135deg,var(--ag),var(--ag2))';el.style.display='flex';el.style.alignItems='center';el.style.justifyContent='center';el.style.color='#fff';el.style.aspectRatio='4/3';el.style.borderRadius='var(--r)';el.innerHTML='<div style="text-align:center;font-size:14px">'+w.title+'</div>'}gw.appendChild(el)})}}
}
// 最新动态
if(d.news&&d.news.length){var ng=ge('ng');if(ng){ng.innerHTML='';ng.style.display='';d.news.forEach(function(item,i){var c=document.createElement('div');c.className='nc f f-d'+(i+1);c.innerHTML='<div class="ni" style="background-image:url('+item.image+')"></div><div class="nb"><div class="nd">'+(item.date.replace('年','.').replace('月','')||'')+'</div><h4>'+item.title+'</h4><p>'+item.desc+'</p></div>';ng.appendChild(c)})}}
// 公众号
if(d.wechat&&d.wechat.length){var wg=ge('wcg');if(wg){wg.innerHTML='';wg.style.display='';d.wechat.forEach(function(a,i){var el=document.createElement('a');el.className='wc f f-d'+(i+1);el.href=a.url||'#';el.target='_blank';el.innerHTML='<div class="wi" style="background-image:url('+(a.image||'')+')"><span class="wt">公众号</span></div><div class="wb"><div class="wd">'+(a.date||'')+'</div><h4>'+a.title+'</h4><p>'+(a.summary||'')+'</p></div>';wg.appendChild(el)})}}
// 联系
if(d.contact){if(d.contact.email)ge('cE').textContent=d.contact.email;if(d.contact.phone)ge('cP').textContent=d.contact.phone;if(d.contact.address)ge('cA').textContent=d.contact.address;if(d.contact.wechat_name)ge('cW').textContent=d.contact.wechat_name}
})();
</script>
'''
    html = html.replace('</head>', data_script + '</head>')
    html = html.replace('</body>', prerender + '</body>')
    return html

@app.route('/index.html')
def page_index(): return serve_page('index.html', 'index')
@app.route('/team.html')
def page_team(): return serve_page('team.html', 'team')
@app.route('/practice.html')
def page_practice(): return serve_page('practice.html', 'practice')
@app.route('/heritage.html')
def page_heritage(): return serve_page('heritage.html', 'heritage')
@app.route('/results.html')
def page_results(): return serve_page('results.html', 'results')
@app.route('/contact.html')
def page_contact(): return serve_page('contact.html', 'contact')

def serve_page(filename, page_name):
    filepath = os.path.join(BASE_DIR, filename)
    if not os.path.exists(filepath):
        return 'Not Found', 404
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()
    return inject_page_data(html, page_name)

# ===================== 静态文件路由（放在最后，避免拦截 API） =====================

@app.route('/<path:filename>')
def static_files(filename):
    if filename.startswith('api/') or filename.startswith('admin/'):
        return 'Not Found', 404
    if filename.startswith('data/') or filename.startswith('templates/') or filename.startswith('outputs/'):
        return 'Forbidden', 403
    if os.path.exists(os.path.join(BASE_DIR, filename)):
        return send_from_directory(BASE_DIR, filename)
    return 'Not Found', 404

# ===================== 启动 =====================

if __name__ == '__main__':
    print('=' * 50)
    print('  行者无疆实践团 — 网站后端')
    print('  ' + '-' * 40)
    print('  前台地址：http://localhost:5000')
    print('  管理后台：http://localhost:5000/admin')
    print('  默认账号：admin / admin123')
    print('=' * 50)
    debug_mode = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)
