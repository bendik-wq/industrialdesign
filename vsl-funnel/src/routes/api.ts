import { type Context, Hono } from 'hono';
import { deleteCookie, setCookie } from 'hono/cookie';
import { type AppEnv, runtimeFrom } from '../app';
import { ApplicationError, saveAnswer, saveContact, submitApplication } from '../funnel/application';
import { getLead } from '../funnel/leads';
import { confirmClientBooking, markBooked } from '../integrations/booking';
import { webCallConfig } from '../integrations/voice';
import { VOICE_AGENT } from '../config';
import { identityFromVisitor, track } from '../tracking/track';
import { COOKIE, resolveVisitor } from '../lib/identity';
import { type CollectPayload, collect } from '../tracking/collect';
import { parseHeartbeat, recordHeartbeat } from '../tracking/vsl';
import { transcribe } from '../lib/speech';
import { react, refreshScoreFor, saveBuyIn, saveNote } from '../webinar/experience';
import { addPhone, answerPoll, chapters, askQuestion, logCalc, offerClick, selfServeAgreement, thankYouAnswer, unlockBonus } from '../webinar/room';
import { liveFeed, postChat, raiseHand } from '../webinar/live';
import { blueprintAction } from '../webinar/blueprint';
import { getRegistration, getSession, heartbeat, markCta, markJoinedLive, moveRegistration, phase, register, registrationNext, webinarBase } from '../webinar/webinar';
import { PassError, activePass, createCheckout, markReviewClicked, passGate } from '../webinar/pass';
import { ensureDealSprint } from '../webinar/deal-sprint';
import { sameOriginWrite } from '../admin/auth';
import { createSprintCheckout, unlockSprint } from '../webinar/sprint';
import { mountLiveApi } from '../live/funnel-routes';
import { challengeApi } from '../challenge/routes';
import { mountQuizApi } from '../quiz/routes';
import { dataRecapSignup } from '../data-recap/signup';
import { submitDataQuiz } from '../data-recap/quiz';

export const api = new Hono<AppEnv>();

const MAX_BODY = 32_000;

/** sendBeacon posts text/plain (no CORS preflight), so parse the raw text as JSON. */
async function readJson<T>(req: Request): Promise<T | null> {
  const text = await req.text();
  if (!text || text.length > MAX_BODY) return null;
  try {
    return JSON.parse(text) as T;
  } catch {
    return null;
  }
}

/** Only accept beacons/API calls from our own pages. */
api.use('*', async (c, next) => {
  const origin = c.req.header('origin');
  if (origin && origin !== new URL(c.req.url).origin) return c.json({ error: 'forbidden' }, 403);
  // State-changing calls must look like they came from our own page. A real browser always sends an
  // Origin or a Sec-Fetch-Site on a POST; a scripted client that sends neither is rejected, so it can't
  // POST around the Origin check. GET beacons (which some browsers send without either) stay open.
  if (c.req.method !== 'GET' && c.req.method !== 'HEAD') {
    const site = c.req.header('sec-fetch-site');
    if (site && site !== 'same-origin') return c.json({ error: 'forbidden' }, 403);
    if (!origin && !(site === 'same-origin')) return c.json({ error: 'forbidden' }, 403);
  }
  c.set('visitor', await resolveVisitor(c, 'beacon'));
  await next();
});

// Client interaction events + browser context.
api.post('/e', async (c) => {
  const body = await readJson<CollectPayload>(c.req.raw);
  if (!body) return c.body(null, 204);
  const ids = await collect(runtimeFrom(c), c.get('visitor'), body);
  return c.json({ ok: true, ids });
});

// VSL player heartbeats.
api.post('/v', async (c) => {
  const hb = parseHeartbeat(await readJson(c.req.raw));
  if (!hb) return c.body(null, 204);
  await recordHeartbeat(runtimeFrom(c), c.get('visitor'), hb);
  return c.body(null, 204);
});

// Cookie consent (EU).
api.post('/consent', async (c) => {
  const body = await readJson<{ granted?: boolean }>(c.req.raw);
  const granted = body?.granted === true;
  setCookie(c, COOKIE.consent, granted ? '1' : '0', { path: '/', maxAge: 180 * 86400, sameSite: 'Lax', secure: new URL(c.req.url).protocol === 'https:' });
  // Withdrawing consent removes the advertising cookies straight away.
  if (!granted) { deleteCookie(c, COOKIE.fbp, { path: '/' }); deleteCookie(c, COOKIE.fbc, { path: '/' }); }
  return c.json({ ok: true, granted });
});

function errorResponse(c: Context<AppEnv>, err: unknown) {
  if (err instanceof ApplicationError) return c.json({ error: err.message, field: err.field ?? null }, err.status);
  console.error('application error', err);
  return c.json({ error: 'Something went wrong — please try again.' }, 500);
}

// Application step 1 (contact) — creates the lead.
api.post('/apply/contact', async (c) => {
  try {
    const body = (await readJson<Record<string, unknown>>(c.req.raw)) ?? {};
    const { lead, eventId } = await saveContact(runtimeFrom(c), c.get('visitor'), body);
    return c.json({ ok: true, ref: lead.ref_code, leadEventId: eventId, firstName: lead.first_name });
  } catch (err) {
    return errorResponse(c, err);
  }
});

// Application steps 2..n — one answer at a time, so partial answers are never lost.
api.post('/apply/answer', async (c) => {
  try {
    const v = c.get('visitor');
    const lead = v.leadId ? await getLead(c.env, v.leadId) : null;
    if (!lead) throw new ApplicationError('Your session expired — please start again', 'contact', 409);
    const body = (await readJson<{ question?: string; value?: unknown }>(c.req.raw)) ?? {};
    const { step } = await saveAnswer(runtimeFrom(c), v, lead, body.question, body.value);
    return c.json({ ok: true, step });
  } catch (err) {
    return errorResponse(c, err);
  }
});

api.post('/apply/submit', async (c) => {
  try {
    const v = c.get('visitor');
    const lead = v.leadId ? await getLead(c.env, v.leadId) : null;
    if (!lead) throw new ApplicationError('Your session expired — please start again', 'contact', 409);
    const body = (await readJson<{ event_id?: string }>(c.req.raw)) ?? {};
    const result = await submitApplication(runtimeFrom(c), v, lead, body.event_id);
    return c.json({ ok: true, next: result.route, tier: result.tier, events: result.events });
  } catch (err) {
    return errorResponse(c, err);
  }
});

// Talk instead of type: turn a short voice clip from the application into text with Cloudflare Workers AI
// (Whisper, on our own Cloudflare account). Only mid-application (a lead exists), rate-limited, never stored.
api.post('/apply/transcribe', async (c) => {
  const rt = runtimeFrom(c);
  const v = c.get('visitor');
  if (rt.settings.VOICE_INPUT.trim().toLowerCase() === 'off') return c.json({ error: 'off' }, 404);
  if (!c.env.AI) return c.json({ error: 'Voice isn’t available right now. Please type your answer.' }, 503);
  if (!v.leadId) return c.json({ error: 'Your session expired — please start again' }, 409);
  const type = (c.req.header('content-type') || '').split(';')[0].trim();
  if (!/^audio\/(webm|mp4|ogg|mpeg|wav|x-m4a|aac)$/.test(type)) return c.json({ error: 'Unsupported audio' }, 415);
  const audio = await c.req.arrayBuffer();
  if (audio.byteLength < 800) return c.json({ text: '' });
  if (audio.byteLength > 4_000_000) return c.json({ error: 'That was a long one — please keep it under 2 minutes.' }, 413);
  const k = `stt:${v.leadId}`;
  const row = await c.env.DB.prepare('SELECT value FROM kv_state WHERE key = ?').bind(k).first<{ value: string }>();
  const r0 = (() => { try { const r = JSON.parse(row?.value ?? '{}') as { n?: number; t?: number }; return r.t && Date.now() - r.t < 3_600_000 ? { n: r.n ?? 0, t: r.t } : { n: 0, t: Date.now() }; } catch { return { n: 0, t: Date.now() }; } })();
  if (r0.n >= 40) return c.json({ error: 'Please type the rest of your answers.' }, 429);
  await c.env.DB.prepare('INSERT INTO kv_state (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value').bind(k, JSON.stringify({ n: r0.n + 1, t: r0.t })).run();
  try {
    return c.json({ text: await transcribe(c.env.AI, audio) });
  } catch (err) {
    console.error('speech-to-text', String(err).slice(0, 300));
    return c.json({ error: 'Didn’t catch that' }, 502);
  }
});

// Calendly's embed reports a booking via postMessage; the browser relays it here.
// It's unverified, so the signed webhook (if connected) later confirms it with the call time.
api.post('/booking/client', async (c) => {
  const v = c.get('visitor');
  const lead = v.leadId ? await getLead(c.env, v.leadId) : null;
  if (!lead) return c.json({ ok: false }, 404);
  const body = (await readJson<{ provider?: string; event_uri?: string }>(c.req.raw)) ?? {};
  const ref = typeof body.event_uri === 'string' ? body.event_uri.slice(0, 300) : null;
  const rt = runtimeFrom(c);
  if (String(body.provider ?? 'calendly') === 'calendly') await confirmClientBooking(rt, lead, ref);
  else await markBooked(rt, lead, { callAt: null, provider: `${String(body.provider).slice(0, 20)}-client`, ref, verified: false });
  return c.json({ ok: true, next: '/breakout' });
});

// One-tap booking on /book (funnel/one-tap.ts): the open times, then the booking itself. Only the lead's own linked
// browser (same-origin, guarded above); rate limited per connection (PUBLIC_RATE_LIMITS) and per lead (in the handlers).
const oneTap = (fn: 'times' | 'confirm') => async (c: Context<AppEnv>) => {
  const rt = runtimeFrom(c);
  const { oneTapLead, oneTapTimes, oneTapConfirm } = await import('../funnel/one-tap');
  const lead = await oneTapLead(rt, c.get('visitor').leadId);
  if (!lead) return c.json({ ok: false, error: 'forbidden' }, 403);
  const body = (await readJson<Record<string, unknown>>(c.req.raw)) ?? {};
  const r = fn === 'times' ? await oneTapTimes(rt, lead, body) : await oneTapConfirm(rt, lead, body);
  c.header('cache-control', 'no-store');
  return c.json(r.body, r.status as 200);
};
api.post('/book/times', oneTap('times'));
api.post('/book/confirm', oneTap('confirm'));

// ── The First Deal Challenge (challenge/routes.ts) ──
api.route('/challenge', challengeApi);

// ── Webinar ──
api.post('/webinar/register', async (c) => {
  try {
    const body = (await readJson<Record<string, unknown>>(c.req.raw)) ?? {};
    const rt = runtimeFrom(c);
    const { registration, created } = await register(rt, c.get('visitor'), body);
    // The thank-you page, or with a paid ticket required (register() marked it) straight on to the ticket's payment.
    // If Checkout can't start, the thank-you page shows the ticket card with its own button.
    const next = await registrationNext(rt, registration, created);
    const thanks = `${webinarBase(rt)}/registered/${registration.token}`;
    return c.json(next === thanks ? { ok: true, next } : { ok: true, next, checkout: true });
  } catch (err) {
    return errorResponse(c, err);
  }
});
async function webinarReg(c: Context<AppEnv>) {
  const rt = runtimeFrom(c);
  const body = (await readJson<Record<string, unknown>>(c.req.raw)) ?? {};
  const reg = typeof body.token === 'string' ? await getRegistration(rt, body.token) : null;
  const session = reg ? await getSession(rt, reg.session_id) : null;
  return { rt, body, reg, session };
}
api.post('/webinar/hb', async (c) => {
  const { rt, body, reg, session } = await webinarReg(c);
  if (!reg || !session) return c.json({ ok: false }, 404);
  return c.json(await heartbeat(rt, reg, session, body));
});
api.post('/webinar/join', async (c) => {
  const { rt, reg, session } = await webinarReg(c);
  const open = session && session.mode === 'live' && Date.now() >= session.starts_at - 10 * 60_000 && ['waiting', 'running'].includes(phase(rt, session));
  if (!reg || !session || !open || (await passGate(rt, reg))) return c.json({ ok: false }, 404);
  await markJoinedLive(rt, reg, session);
  return c.json({ ok: true, url: session.join_url });
});
api.post('/webinar/cta', async (c) => {
  const { rt, reg } = await webinarReg(c);
  if (!reg) return c.json({ ok: false }, 404);
  await markCta(rt, reg);
  return c.json({ ok: true });
});
// ── Inside the masterclass room ──
const roomAction = (fn: (rt: ReturnType<typeof runtimeFrom>, reg: NonNullable<Awaited<ReturnType<typeof getRegistration>>>, body: Record<string, unknown>, session: NonNullable<Awaited<ReturnType<typeof getSession>>>) => Promise<unknown>) => async (c: Context<AppEnv>) => {
  try {
    const { rt, body, reg, session } = await webinarReg(c);
    if (!reg || !session) return c.json({ ok: false }, 404);
    return c.json(await fn(rt, reg, body, session));
  } catch (err) {
    return errorResponse(c, err);
  }
};
// Readiness score: recomputed after each answer that feeds it (poll, calculator, thank-you answer).
for (const path of ['/webinar/poll', '/webinar/calc', '/webinar/commit']) {
  api.use(path, async (c, next) => {
    const raw = await c.req.raw.clone().text().catch(() => '');
    await next();
    try { await refreshScoreFor(runtimeFrom(c), (JSON.parse(raw) as { token?: unknown }).token); } catch (err) { console.error('readiness score', String(err).slice(0, 200)); }
  });
}
api.post('/webinar/poll', roomAction((rt, reg, body) => answerPoll(rt, reg, body)));
api.post('/webinar/ask', roomAction((rt, reg, body) => askQuestion(rt, reg, body)));
api.post('/webinar/calc', roomAction((rt, reg, body) => logCalc(rt, reg, body)));
api.post('/webinar/bonus', roomAction(async (rt, reg, body, session) => ({ ...(await unlockBonus(rt, reg, session, body)), url: `${webinarBase(rt)}/worksheet/${reg.token}` })));
api.post('/webinar/note', roomAction((rt, reg, body) => saveNote(rt, reg, body)));
api.post('/webinar/react', roomAction((rt, reg, body) => react(rt, reg, body, chapters(rt))));
api.post('/webinar/buyin', roomAction((rt, reg, body) => saveBuyIn(rt, reg, body)));
api.post('/webinar/blueprint', roomAction((rt, reg, body, session) => blueprintAction(rt, reg, session, body)));
api.post('/webinar/offer', roomAction((rt, reg, body) => offerClick(rt, reg, body)));
api.post('/webinar/start', roomAction((rt, reg) => selfServeAgreement(rt, reg)));
api.post('/webinar/commit', roomAction((rt, reg, body) => thankYouAnswer(rt, reg, body)));
// The real live layer: showing chat, presence, announcements, "get a call from Josh's team".
api.post('/webinar/live/feed', roomAction((rt, reg, body, session) => liveFeed(rt, reg, session, body)));
api.post('/webinar/live/chat', roomAction((rt, reg, body, session) => postChat(rt, reg, session, body)));
api.post('/webinar/live/raise', roomAction((rt, reg, body, session) => raiseHand(rt, reg, session, body)));
api.post('/webinar/phone', async (c) => roomAction((rt, reg, body) => addPhone(rt, reg, body, c.get('visitor').geo.country))(c));
// One click to Stripe Checkout (the offer, or a paid seat), email prefilled; and the buyer's session-booking click.
api.post('/webinar/checkout', async (c) => {
  try {
    const { rt, body, reg } = await webinarReg(c);
    if (!reg) return c.json({ ok: false, error: 'Link not found' }, 404);
    if (body.kind === 'seat' && (await import('../webinar/ticket-pay')).embeddedTicketOn(rt.settings) && (await passGate(rt, reg))) {
      return c.json({ ok: true, next: (await import('../webinar/ticket-pay')).ticketPayUrl(rt, reg.token) });
    }
    const r = await createCheckout(rt, reg, { kind: body.kind === 'seat' ? 'seat' : 'offer', from: body.from === 'room' ? 'room' : 'ty' });
    return c.json({ ok: true, ...r, ...('paid' in r ? { next: `${webinarBase(rt)}/registered/${reg.token}` } : {}) });
  } catch (err) {
    if (err instanceof PassError) return c.json({ ok: false, error: err.message }, err.status as 400);
    return errorResponse(c, err);
  }
});
// The First Deal Sprint: unlock at the pitch (the server checks the clock / position), and its checkout
// (one payment or the plan), refused before the pitch and after the offer deadline.
api.post('/webinar/sprint/unlock', roomAction((rt, reg, body, session) => unlockSprint(rt, reg, session, body)));
api.post('/webinar/sprint/checkout', async (c) => {
  try {
    const { rt, body, reg } = await webinarReg(c);
    if (!reg) return c.json({ ok: false, error: 'Link not found' }, 404);
    const r = await createSprintCheckout(rt, reg, { plan: body.plan === true, from: body.from === 'offer' ? 'offer' : 'room' });
    return c.json({ ok: true, ...r, ...('paid' in r ? { next: `${webinarBase(rt)}/offer/${reg.token}` } : {}) });
  } catch (err) {
    if (err instanceof PassError) return c.json({ ok: false, error: err.message }, err.status as 400);
    return errorResponse(c, err);
  }
});
// One-click Sprint for Whop ticket buyers: the confirm step's numbers, then the charge on the ticket's card.
// Same-origin only; same gate as checkout; one attempt in flight per registration (see one-click.ts).
for (const [path, run] of [
  ['/webinar/sprint/one-click/quote', (rt: ReturnType<typeof runtimeFrom>, reg: NonNullable<Awaited<ReturnType<typeof getRegistration>>>, ip: string | null) => import('../webinar/one-click').then((m) => m.oneClickQuote(rt, reg, { ip }))],
  ['/webinar/sprint/one-click', (rt: ReturnType<typeof runtimeFrom>, reg: NonNullable<Awaited<ReturnType<typeof getRegistration>>>) => import('../webinar/one-click').then((m) => m.oneClickSprint(rt, reg))],
] as const) {
  api.post(path, async (c) => {
    if (!sameOriginWrite(c)) return c.json({ ok: false, error: 'forbidden' }, 403);
    try {
      const { rt, reg } = await webinarReg(c);
      if (!reg) return c.json({ ok: false, error: 'Link not found' }, 404);
      return c.json(await run(rt, reg, c.req.header('cf-connecting-ip') ?? null));
    } catch (err) {
      if (err instanceof PassError) return c.json({ ok: false, error: err.message }, err.status as 400);
      return errorResponse(c, err);
    }
  });
}
// The masterclass room's application sheet and the Sprint's in-room payment sheet (webinar/room-convert.ts).
api.post('/webinar/app/event', roomAction(async (rt, reg, body) => (await import('../webinar/room-convert')).applicationEvent(rt, reg, body)));
api.post('/webinar/app', async (c) => {
  try {
    const { rt, body, reg } = await webinarReg(c);
    if (!reg) return c.json({ ok: false, error: 'Link not found' }, 404);
    const m = await import('../webinar/room-convert');
    try {
      return c.json(await m.submitMasterclassApplication(rt, reg, body, c.req.raw));
    } catch (e) {
      if (e instanceof m.AppSubmitError) return c.json({ ok: false, error: e.message, field: e.field ?? null }, e.status);
      throw e;
    }
  } catch (err) {
    return errorResponse(c, err);
  }
});
api.post('/webinar/sprint/pay', async (c) => {
  if (!sameOriginWrite(c)) return c.json({ ok: false, error: 'forbidden' }, 403);
  try {
    const { rt, reg } = await webinarReg(c);
    if (!reg) return c.json({ ok: false, error: 'Link not found' }, 404);
    return c.json(await (await import('../webinar/room-convert')).sprintPaySheet(rt, reg));
  } catch (err) {
    if (err instanceof PassError) return c.json({ ok: false, error: err.message }, err.status as 400);
    return errorResponse(c, err);
  }
});
// The ticket paid on our own page: the confirmation token from Whop's payment elements becomes the payment,
// with the card saved for the one-click Sprint (ticket-pay.ts). Same-origin only.
api.post('/webinar/ticket/pay', async (c) => {
  if (!sameOriginWrite(c)) return c.json({ ok: false, error: 'forbidden' }, 403);
  try {
    const { rt, body, reg } = await webinarReg(c);
    if (!reg) return c.json({ ok: false, error: 'Link not found' }, 404);
    return c.json(await (await import('../webinar/ticket-pay')).payTicket(rt, reg, { confirmationToken: body.confirmation_token }));
  } catch (err) {
    if (err instanceof PassError) return c.json({ ok: false, error: err.message }, err.status as 400);
    return errorResponse(c, err);
  }
});
// The optional ticket add-on (ticket-addon.ts): one click on the ticket's saved card, from the thank-you page. Same-origin only.
api.post('/webinar/ticket/addon', async (c) => {
  if (!sameOriginWrite(c)) return c.json({ ok: false, error: 'forbidden' }, 403);
  try {
    const { rt, reg } = await webinarReg(c);
    if (!reg) return c.json({ ok: false, error: 'Link not found' }, 404);
    return c.json(await (await import('../webinar/ticket-addon')).buyAddon(rt, reg));
  } catch (err) {
    return errorResponse(c, err);
  }
});
// The optional deposit add-on (sales/deposit-addon.ts): one click on the deposit's card from the welcome page, or "No thanks". Same-origin only.
api.post('/deposit/addon', async (c) => {
  if (!sameOriginWrite(c)) return c.json({ ok: false, error: 'forbidden' }, 403);
  try {
    const body = await c.req.json<Record<string, unknown>>().catch(() => ({} as Record<string, unknown>));
    return c.json(await (await import('../sales/deposit-addon')).buyDepositAddon(runtimeFrom(c), body.t));
  } catch (err) {
    return errorResponse(c, err);
  }
});
api.post('/deposit/addon/decline', async (c) => {
  if (!sameOriginWrite(c)) return c.json({ ok: false, error: 'forbidden' }, 403);
  const body = await c.req.json<Record<string, unknown>>().catch(() => ({} as Record<string, unknown>));
  return c.json(await (await import('../sales/deposit-addon')).declineDepositAddon(runtimeFrom(c), body.t));
});
// The buyer booked the kickoff in the calendar on their Sprint page (Calendly's own "scheduled" message).
api.post('/webinar/sprint/kickoff', roomAction(async (rt, reg) => {
  const pass = await activePass(rt, reg.lead_id);
  if (!pass) return { ok: false };
  await ensureDealSprint(rt, pass);
  const now = Date.now();
  await rt.env.DB.prepare('UPDATE deal_sprints SET kickoff_booked_at = COALESCE(kickoff_booked_at, ?), updated_at = ? WHERE pass_id = ?').bind(now, now, pass.id).run();
  return { ok: true };
}));
api.post('/webinar/pass/review', async (c) => {
  const { rt, body } = await webinarReg(c);
  return c.json(await markReviewClicked(rt, String(body.token ?? '')));
});
api.post('/webinar/move', async (c) => {
  try {
    const { rt, body, reg } = await webinarReg(c);
    if (!reg) return c.json({ ok: false, error: 'Link not found' }, 404);
    const { registration } = await moveRegistration(rt, reg, String(body.session_id ?? ''));
    return c.json({ ok: true, next: `${webinarBase(rt)}/registered/${registration.token}` });
  } catch (err) {
    return errorResponse(c, err);
  }
});

// "Talk now" browser call: only for applicants, rate-limited, never for people who opted out.
api.post('/voice/start', async (c) => {
  const v = c.get('visitor');
  const lead = v.leadId ? await getLead(c.env, v.leadId) : null;
  if (!lead) return c.json({ error: 'Apply first, then you can talk to the assistant.' }, 403);
  if (lead.do_not_call_at) return c.json({ error: 'You asked us not to call you, so voice calls are switched off for you. Message us on WhatsApp or email instead.' }, 403);
  const rt = runtimeFrom(c);
  const recent = await c.env.DB.prepare("SELECT COUNT(*) AS n FROM events WHERE lead_id = ? AND name = 'voice_web_start' AND ts > ?").bind(lead.id, Date.now() - 86_400_000).first<{ n: number }>();
  if ((recent?.n ?? 0) >= VOICE_AGENT.webCallsPerDay) return c.json({ error: 'You’ve reached today’s limit for assistant calls. Book a time with the team instead.' }, 429);
  const cfg = await webCallConfig(rt, lead);
  if (!cfg) return c.json({ error: 'Voice calls are not available right now.' }, 503);
  // The click on "Start the call" next to the AI + recording disclosure is the consent; keep a record of what they saw.
  await track(rt, identityFromVisitor(v, null, lead.id), { name: 'voice_web_start', source: 'server', props: { disclosure: VOICE_AGENT.disclosureVersion, text: VOICE_AGENT.webDisclosure } });
  return c.json({ ok: true, ...cfg });
});

// ── Live webinar funnel and the engagement deposit (src/live/routes.ts) ──
mountLiveApi(api);
mountQuizApi(api); // the acquisition readiness quiz: /api/quiz/* (src/quiz)
// The Data Dividend page's interest list (/data-recap): first name and email, tagged data-recap:interest.
api.post('/data-recap', async (c) => {
  try {
    const body = (await readJson<Record<string, unknown>>(c.req.raw)) ?? {};
    return c.json(await dataRecapSignup(runtimeFrom(c), c.get('visitor'), body));
  } catch (err) {
    return errorResponse(c, err);
  }
});
// The Data Value Score quiz (/data-quiz): answers, first name and email in; score, tier and gaps out.
api.post('/data-quiz', async (c) => {
  try {
    const body = (await readJson<Record<string, unknown>>(c.req.raw)) ?? {};
    return c.json(await submitDataQuiz(runtimeFrom(c), c.get('visitor'), body));
  } catch (err) {
    return errorResponse(c, err);
  }
});
