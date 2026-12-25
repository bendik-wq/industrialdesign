#!/usr/bin/env python3
"""Builds creatives-v8.html and creatives-call1.html (next to this file) from v8-head.html plus the frames below.
Each frame's HTML comment names its copy template and research source. Run: python3 src/build_v8.py"""
import pathlib
HERE = pathlib.Path(__file__).resolve().parent   # ads/paramount/src
HEAD = (HERE / 'v8-head.html').read_text()

ARROW = '<svg viewBox="0 0 48 48" fill="none"><path d="M24 7v32M11 27l13 13 13-13" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def go(text, sub=''):
    s = f'<small>{sub}</small>' if sub else ''
    return f'<div class="go"><div>{s}{text}</div><i>{ARROW}</i></div>'
def facts(*xs):
    return '<div class="facts">' + ''.join(f'<span>{x}</span>' for x in xs) + '</div>'
def logo(light=False, dark=False):
    c = ' k' if dark else ('' if light else ' w')
    return f'<img class="logo{c}" data-logo alt="Paramount Physiotherapy">'
def photo(key, h, pos='50% 40%', size='cover', fade=(.45, .72), bg='13,33,41', scrim=True):
    a, b = fade
    return (f'<div class="photo" data-photo="{key}" style="height:{h}px; background-size:{size}; background-position:{pos}"></div>'
            f'<div class="fade" style="top:0; height:{h}px; background:linear-gradient(180deg, rgba({bg},0) {int(a*100)}%, rgba({bg},.72) {int(b*100)}%, rgb({bg}) 100%)"></div>'
            + ('<div class="scrim"></div>' if scrim else ''))
def frame(fid, cls, inner, note):
    return f'\n<!-- {note} -->\n<section class="frame {cls}" id="{fid}">{inner}</section>\n'

BOOK = go('Book a 60-min assessment')
F_STD = facts('No GP referral†', 'Health fund rebates', 'Open 6 days')
REF = '<div class="fine">†Medicare and DVA need a GP referral.</div>'

v8 = []
# 1 · Back / sciatica · PDF 02.05 Something Happens
v8.append(frame('v8-1-socks', '', photo('v8_socks', 720, '62% 0%', '124%') + logo() + f'''
<div class="stack">
  <div class="lab">Physio for back pain &amp; sciatica · Williamstown</div>
  <div class="h x130">He sits down<br>just to put<br><em>his socks on.</em></div>
  <div class="p">First the socks. Then the shoelaces. It isn’t always age. <b>Finding what’s driving it</b> is where our 60 minutes starts.</div>
</div>{F_STD}{BOOK}{REF}''', 'PDF 02.05 Something Happens · moment: socks on the edge of the bed (QVC community, Bike Forums sciatica threads)'))

# 2 · Back · skill How Come opener
v8.append(frame('v8-2-sneeze', 'sand', logo(dark=True) + f'''
<div class="stack top">
  <div class="lab">Physio for back pain · Williamstown</div>
  <div class="h x130">How come a<br><em>sneeze</em> makes him<br>grab the bench?</div>
  <div class="steps" style="margin-top:14px">
    <div><small>01</small>He braces before every sneeze.</div>
    <div><small>02</small>Bends at the knees for the dishwasher.</div>
    <div><small>03</small>Hasn’t lifted the esky since last summer.</div>
  </div>
  <div class="p" style="margin-top:6px">Backs are usually stronger than they feel. The plan starts with <b>what’s driving it</b>, then builds strength around it.</div>
</div>{F_STD}{BOOK}{REF}''', 'Skill: How Come opener · moment: bracing before a sneeze (scoliosis.org, HealthUnlocked Pain Concern)'))

# 3 · Back, parents · PDF 02.11 Two Types of [symptom]
v8.append(frame('v8-3-car-seat', 'sage', logo(dark=True) + f'''
<div class="stack top">
  <div class="lab">Physio for back pain · Williamstown</div>
  <div class="h x120">Some back pain<br>comes and goes.<br><em>Hers waits at<br>the car seat.</em></div>
  <div style="display:flex; align-items:center; gap:36px; margin-top:6px">
    <div class="big" style="color:var(--teal2)">6<span style="font-size:.5em">×</span></div>
    <div class="p" style="font-size:36px; color:var(--ink)">a day: lean in, twist,<br>lift 12 kilos into<br>the back seat.</div>
  </div>
  <div class="p">When it’s still there after a few weeks, it’s worth finding out <b>what’s driving it.</b></div>
</div>{F_STD}{BOOK}{REF}''', 'PDF 02.11 Two Types of [symptom] ("the ones that come and go… and the ones that stay") · moment: car-seat lift six times a day (Mumsnet)'))

# 4 · Knee arthritis · PDF 03.06 "Wouldn't it be nice…?"
v8.append(frame('v8-4-stairs', '', photo('v8_stairs', 640, '50% 30%', '112%') + logo() + f'''
<div class="stack">
  <div class="lab">Physio for knee arthritis · Williamstown</div>
  <div class="h x120">One step at a time.<br>Handrail the<br><em>whole way down.</em></div>
  <div class="p" style="color:var(--sand); font-weight:600">Wouldn’t it be nice to know where to start?</div>
  <div class="p">Australia’s knee arthritis care standard puts education and exercise first. So her plan starts with <b>strength, measured.</b></div>
</div>{F_STD}{BOOK}{REF}''', 'PDF 03.06 "Wouldn\'t it be nice…?" · moment: stairs one at a time, gripping the rail (Mayo Clinic Connect, Creaky Joints)'))

# 5 · Shoulder · PDF 05.22 A Few Key Changes
v8.append(frame('v8-5-seatbelt', '', logo() + f'''
<div class="stack top">
  <div class="lab">Physio for shoulder pain · Williamstown</div>
  <div class="h x130">Her shoulder<br>didn’t go<br><em>all at once.</em></div>
  <div class="steps" style="margin-top:14px">
    <div><small>01</small>First, reaching back for the seatbelt.</div>
    <div><small>02</small>Then the top shelf.</div>
    <div class="now"><small>03</small>Now, doing up her hair.</div>
  </div>
  <div class="p" style="margin-top:6px">A shoulder that slowly stops reaching is worth checking, not just resting. The 60 minutes works out <b>what’s stuck, and why.</b></div>
</div>{F_STD}{BOOK}{REF}''', 'PDF 05.22 A Few Key Changes · moment: reaching back for the seatbelt (clinic blogs, Patient.info frozen-shoulder tips)'))

# 6 · Plantar heel · PDF 02.10 "By the time…" chain
v8.append(frame('v8-6-kettle', 'light', logo(True) + f'''
<div class="stack top">
  <div class="lab">Physio for plantar heel pain · Williamstown</div>
  <div class="h x150">Hobble to<br>the kettle.<br><em>Walk it off.</em><br><span class="dim">Repeat.</span></div>
  <div class="p" style="margin-top:8px">By the time the kettle’s boiled, it’s eased. By the end of the shift, it’s back. That pattern often points to plantar heel pain, and care usually starts with <b>calf strength, taping and load advice.</b></div>
</div>{F_STD}{BOOK}{REF}''', 'PDF 02.10 "By the time…" chain · moment: the morning hobble, worse after a 12-hour shift (allnurses)'))

# 7 · Seeing a physio at all · PDF 05.16 Designed for Someone Else
v8.append(frame('v8-7-watched', '', photo('v8_watched', 700, '50% 30%', '112%') + logo() + f'''
<div class="stack">
  <div class="lab">The first visit · 60 minutes, one-on-one</div>
  <div class="h x150">Shown. Watched.<br><em>Adjusted.</em></div>
  <div class="p">Her plan is built around her body, her week and her goals. Every exercise is shown, watched and adjusted <b>before she leaves.</b></div>
</div>{F_STD}{BOOK}{REF}''', 'PDF 05.16 Designed for Someone Else · insight: people want exercises shown, then watched (Healthwatch England 2026; Care Opinion, HealthUnlocked)'))

# 8 · Cost · skill BAC Pre-Close (investment frame)
v8.append(frame('v8-8-first-one-counts', '', logo() + f'''
<div class="stack top">
  <div class="lab">The first visit · Williamstown</div>
  <div class="h x120">Her extras cover<br>only stretches<br>so far. <em>So the<br>first visit counts.</em></div>
  <div class="steps spec" style="margin-top:14px">
    <div><small>60</small>minutes, one-on-one.</div>
    <div><small>3</small>parts: testing, treatment, a plan to take home.</div>
    <div><small>$220</small>usually 30–50% back from health funds.*</div>
  </div>
</div>{F_STD}{BOOK}<div class="fine">*All private funds, depending on cover. †Medicare and DVA need a GP referral.</div>''', 'Skill: BAC Pre-Close (investment frame) · insight: annual extras limits cover only a few visits (Australian Frequent Flyer forum)'))

call = []
CALL = go('Call the clinic', 'Prefer to talk it through?')
TEL = '<div class="tel"><span>(03)</span> 9989 0106</div>'
F_CALL = facts('Open 6 days', 'Till 7pm Mon–Thu', '2/83 Stevedore St')

# 1 · Reception photo · skill Inviting close
call.append(frame('call1-1-ring', '', photo('c_desk', 720, '30% 20%', '112%', fade=(.5, .78), scrim=False) + f'''
<div class="stack">
  <div class="h x112">Rather ring<br>than <em>click?</em></div>
  {TEL}
  <div class="p">Ask anything first: cost, referrals, times, or which physio to see.</div>
</div>{F_CALL}{CALL}''', 'Skill: Inviting close · insight: most patients, and most older patients, still prefer to book by phone (Phreesia, Zion & Zion surveys)'))

# 2 · Type only · skill Assumptive Questions
call.append(frame('call1-2-ask', 'sand', logo(dark=True) + f'''
<div class="stack top">
  <div class="lab">Paramount Physiotherapy · Williamstown</div>
  <div class="h x150">Not sure it’s<br>a physio thing?<br><em>Ring and ask.</em></div>
  <div class="rule" style="margin-top:20px"></div>
  {TEL}
  <div class="p">Back, knee, heel or shoulder: one call to check times, who to see, and what it costs.</div>
</div>{F_CALL}{CALL}''', 'Skill: Assumptive Questions · insight: people ring to ask "is this something physio can help with?" before booking'))

# 3 · Reception close-up · PDF 05.13 What the [avatar] Hears
call.append(frame('call1-3-out-loud', '', photo('c_desk2', 660, '100% 0%', 'cover', fade=(.5, .78), scrim=False) + f'''
<div class="stack">
  <div class="h x120">Some questions<br>are quicker to ask<br><em>out loud.</em></div>
  <div class="p">What will it cost? Does she need a referral? Can she come after work? <b>One call usually sorts it.</b></div>
  {TEL}
</div>{F_CALL}{CALL}''', 'PDF 05.13 What the [avatar] Hears ("here\'s a better way") · insight: booking tools often push people back to the phone anyway'))

# 4 · Q&A · skill Assumptive Questions
call.append(frame('call1-4-three-questions', 'light', logo(True) + f'''
<div class="stack">
  <div class="h x120">Three things<br><em>people ring to ask.</em></div>
  <div class="qa">
    <div><q>Do I need a GP referral?</q><b>No. <span>Book direct.</span>†</b></div>
    <div><q>What will I get back?</q><b>Usually <span>30–50% from health funds.</span>*</b></div>
    <div><q>Can I come after work?</q><b>Till 7pm Mon–Thu. <span>Open 6 days.</span></b></div>
  </div>
  {TEL}
</div>{F_CALL}{go('Call the clinic', 'Got a fourth question?')}<div class="fine">*All private funds, depending on cover. †Medicare and DVA need a GP referral.</div>''', 'Skill: Assumptive Questions · the three questions people ring about: referral, rebate, hours'))

# 5 · Adult children booking for parents · PDF 02.21 Everyone Came First
call.append(frame('call1-5-for-dad', '', photo('c_dad', 680, '70% 0%', '118%') + logo() + f'''
<div class="stack">
  <div class="h x112">Booking for<br>Mum or Dad?<br><em>Ring the clinic.</em></div>
  <div class="p">Questions about his knee, his health fund or the best time to come in are easier on the phone.</div>
  {TEL}
</div>{F_CALL}{CALL}''', 'PDF 02.21 Everyone Came First · insight: older adults prefer phone booking, and adult children often book for them'))

SCRIPT = '''
<script>
  const slots = window.SLOTS || {};
  document.querySelectorAll('[data-photo]').forEach((el) => {
    const src = slots[el.dataset.photo];
    if (src) el.style.backgroundImage = `url("${src}")`;
    else el.style.background = 'repeating-linear-gradient(135deg,#2a3a45 0 18px,#22313b 18px 36px)';
  });
  document.querySelectorAll('[data-logo]').forEach((el) => { if (slots.logo) el.src = slots.logo; else el.replaceWith(Object.assign(document.createElement('b'), { textContent: 'Paramount Physiotherapy' })); });
  document.body.dataset.ready = '1';
</script>
</body>
</html>
'''
for name, title, frames in [('v8', 'Paramount Physiotherapy: v8 (research moments, Sultanic templates, big book button)', v8),
                            ('call1', 'Paramount Physiotherapy: call ads for the landline (call1)', call)]:
    (HERE / f'creatives-{name}.html').write_text(HEAD.replace('{{TITLE}}', title) + ''.join(frames) + SCRIPT)
print('built')
