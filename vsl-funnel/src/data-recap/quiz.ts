import type { Runtime } from '../app';
import type { VisitorCtx } from '../lib/identity';
import { newId, newRefCode } from '../lib/ids';
import { type Lead, cleanName, getLead, getLeadByEmail, linkVisitor, validateEmail } from '../funnel/leads';
import { ApplicationError, attributionFor } from '../funnel/application';
import { identityFromLead, identityFromVisitor, track } from '../tracking/track';
import { TAG as INTEREST_TAG } from './signup';

/**
 * The Data Value Score quiz (/data-quiz): seven taps on what makes a business's data licensable, an email gate, then
 * a score out of 100, a tier and the two gaps holding it back. Scoring happens here (the browser only shows what this
 * returns). It's an indicator of how licensable the data looks, not a valuation, and the page and email say so.
 */
export const PATH = '/data-quiz';
const NEW_LEADS_PER_IP_HOUR = 8;

type Opt = { id: string; label: string; pts: number };
export type FactorId = 'industry' | 'sites' | 'years' | 'volume' | 'structure' | 'rights' | 'goal';
export const QUESTIONS: { id: FactorId; max: number; options: Opt[] }[] = [
  { id: 'industry', max: 20, options: [
    { id: 'health', label: 'Medical, allied health or physio clinics', pts: 20 },
    { id: 'dental_vet', label: 'Dental or veterinary', pts: 18 },
    { id: 'professional', label: 'Professional services (accounting, legal, finance)', pts: 13 },
    { id: 'trades', label: 'Trades or home services', pts: 10 },
    { id: 'retail', label: 'Retail, hospitality or fitness', pts: 9 },
    { id: 'other', label: 'Something else', pts: 8 },
  ] },
  { id: 'sites', max: 15, options: [
    { id: '1', label: '1 site', pts: 4 }, { id: '2_3', label: '2–3 sites', pts: 8 }, { id: '4_10', label: '4–10 sites', pts: 12 }, { id: '11', label: '11 or more', pts: 15 },
  ] },
  { id: 'years', max: 15, options: [
    { id: 'lt2', label: 'Under 2 years', pts: 2 }, { id: '2_5', label: '2–5 years', pts: 8 }, { id: '5_10', label: '5–10 years', pts: 13 }, { id: '10', label: 'More than 10 years', pts: 15 },
  ] },
  { id: 'volume', max: 20, options: [
    { id: 'lt5k', label: 'Under 5,000', pts: 4 }, { id: '5_25k', label: '5,000–25,000', pts: 10 }, { id: '25_100k', label: '25,000–100,000', pts: 15 }, { id: '100k', label: 'More than 100,000', pts: 20 },
  ] },
  { id: 'structure', max: 15, options: [
    { id: 'paper', label: 'Mostly paper or spreadsheets', pts: 2 }, { id: 'mixed', label: 'A mix of systems', pts: 6 },
    { id: 'one', label: 'One software system per site', pts: 11 }, { id: 'unified', label: 'One system across every site', pts: 15 },
  ] },
  { id: 'rights', max: 15, options: [
    { id: 'unsure', label: "I'm not sure", pts: 5 }, { id: 'no', label: 'No', pts: 2 }, { id: 'some', label: 'Partly, for some records', pts: 9 }, { id: 'yes', label: 'Yes, and a lawyer has checked', pts: 15 },
  ] },
  { id: 'goal', max: 0, options: [
    { id: 'buy', label: 'Buy competitors', pts: 0 }, { id: 'open', label: 'Open new sites', pts: 0 }, { id: 'debt', label: 'Pay down debt', pts: 0 }, { id: 'cash', label: 'Take money off the table', pts: 0 },
  ] },
];

export const TIERS = [
  { id: 'goldmine', min: 80, name: 'Data Goldmine', line: 'Your data has most of what AI buyers look for. The open question is how much, and how to use it to grow.' },
  { id: 'hidden', min: 60, name: 'Hidden Asset', line: "There's real value in what you hold. Close your gaps and it gets a lot easier to price and license." },
  { id: 'untapped', min: 40, name: 'Untapped', line: "You have the raw material, but it isn't packaged the way buyers want it yet. Every acquisition adds to it." },
  { id: 'early', min: 0, name: 'Early Stage', line: "Your own data probably isn't licensable yet. The bigger play is buying businesses that already have it." },
] as const;

const GAP_COPY: Record<Exclude<FactorId, 'industry' | 'goal'>, { title: string; fix: string }> = {
  sites: { title: 'Scale', fix: 'Buyers want volume, and every site adds records. Buying nearby competitors with no money down multiplies what you hold.' },
  years: { title: 'History', fix: 'Buyers pay for years of records. An older competitor brings its whole history with it.' },
  volume: { title: 'Volume', fix: 'More records means a bigger licence. Roll-ups are the fastest way to add them.' },
  structure: { title: 'Structure', fix: "Messy or paper records can't be licensed easily. The first fix is moving every site onto one system." },
  rights: { title: 'Rights', fix: 'Your terms and consents decide what you can license. Get a lawyer to check them before any deal.' },
};

export type Answers = Partial<Record<FactorId, string>>;

export function cleanAnswers(raw: unknown): Answers {
  const out: Answers = {};
  if (!raw || typeof raw !== 'object') return out;
  for (const q of QUESTIONS) {
    const v = (raw as Record<string, unknown>)[q.id];
    if (typeof v === 'string' && q.options.some((o) => o.id === v)) out[q.id] = v;
  }
  return out;
}

export function scoreDataQuiz(a: Answers) {
  let score = 0;
  const ratios: { id: keyof typeof GAP_COPY; r: number }[] = [];
  for (const q of QUESTIONS) {
    const opt = q.options.find((o) => o.id === a[q.id]);
    score += opt?.pts ?? 0;
    if (q.id !== 'industry' && q.id !== 'goal') ratios.push({ id: q.id, r: (opt?.pts ?? 0) / q.max });
  }
  const tier = TIERS.find((t) => score >= t.min)!;
  const gaps = ratios.filter((g) => g.r < 1).sort((x, y) => x.r - y.r).slice(0, 2).map((g) => ({ id: g.id, ...GAP_COPY[g.id] }));
  const multiSite = a.sites !== undefined && a.sites !== '1';
  return { score, tier: { id: tier.id, name: tier.name, line: tier.line }, gaps, multiSite, goal: a.goal ?? null };
}

/** POST /api/data-quiz: the gate. Scores the answers, creates or matches the lead, tags it, emails the score once. */
export async function submitDataQuiz(rt: Runtime, v: VisitorCtx, body: Record<string, unknown>) {
  const answers = cleanAnswers(body.answers);
  if (QUESTIONS.some((q) => !answers[q.id])) throw new ApplicationError('Please answer every question first', 'answers');
  const firstName = cleanName(body.first_name);
  const emailCheck = validateEmail(body.email);
  if (!firstName) throw new ApplicationError('Please enter your first name', 'first_name');
  if (!emailCheck) throw new ApplicationError('Please enter a valid email address', 'email');
  if (emailCheck.disposable) throw new ApplicationError('Please use your real email address — your score goes there', 'email');
  const { overLimit } = await import('../lib/ratelimit');
  if (await overLimit(rt.env, `data-quiz:${v.ip ?? 'unknown'}`, NEW_LEADS_PER_IP_HOUR)) {
    throw new ApplicationError('Too many tries from this connection. Please try again in an hour.', undefined, 429);
  }
  const result = scoreDataQuiz(answers);

  const now = Date.now();
  let lead = await getLeadByEmail(rt.env, emailCheck.email);
  let newLead = false;
  if (!lead) {
    const { last, first } = await attributionFor(rt, v);
    const id = newId('l');
    await rt.env.DB.prepare(
      `INSERT INTO leads (id, ref_code, created_at, updated_at, visitor_id, session_id, first_name, email, phone, whatsapp_opt_in, step_reached, status,
         channel, utm_source, utm_medium, utm_campaign, utm_content, utm_term, click_id, click_type, ft_channel, ft_source, ft_campaign, ft_content,
         landing_path, variant, country, city, device, fbp, fbc, timezone)
       VALUES (?,?,?,?,?,?,?,?,NULL,0,0,'partial',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)`,
    ).bind(
      id, newRefCode(), now, now, v.visitorId, v.sessionId, firstName, emailCheck.email,
      last?.channel ?? 'Direct', last?.utm_source ?? null, last?.utm_medium ?? null, last?.utm_campaign ?? null, last?.utm_content ?? null, last?.utm_term ?? null,
      last?.click_id ?? null, last?.click_type ?? null, first?.ft_channel ?? null, first?.ft_source ?? null, first?.ft_campaign ?? null, first?.ft_content ?? null,
      last?.landing_path ?? PATH, v.variant, v.geo.country, v.geo.city, v.ua?.device ?? null, v.fbp, v.fbc, v.geo.timezone,
    ).run();
    lead = (await getLead(rt.env, id))!;
    newLead = true;
    await linkVisitor(rt.env, v.visitorId, lead.id);
  }
  // The latest quiz's tags replace earlier ones; the training's interest tag stays.
  const db = rt.env.DB;
  const tags = [`data-quiz:${result.tier.id}`, `data-quiz:industry:${answers.industry}`, `data-quiz:sites:${answers.sites}`, `data-quiz:goal:${answers.goal}`];
  await db.batch([
    db.prepare("DELETE FROM lead_tags WHERE lead_id = ? AND source = 'data-quiz'").bind(lead.id),
    ...tags.map((t) => db.prepare("INSERT OR IGNORE INTO lead_tags (lead_id, tag, source, created_at) VALUES (?, ?, 'data-quiz', ?)").bind(lead.id, t, now)),
    db.prepare("INSERT OR IGNORE INTO lead_tags (lead_id, tag, source, created_at) VALUES (?, ?, 'data-recap', ?)").bind(lead.id, INTEREST_TAG, now),
  ]);

  const id = newLead ? identityFromVisitor(v, null, lead.id) : await identityFromLead(rt.env, lead.id);
  await track(rt, id, { name: 'data_quiz_lead', source: 'server', path: PATH, props: { score: result.score, tier: result.tier.id, industry: answers.industry, sites: answers.sites, goal: answers.goal, new_lead: newLead } });
  if (!lead.unsubscribed_at) rt.waitUntil(sendScoreEmail(rt, lead, result).then(() => undefined).catch((e) => console.error('data-quiz email failed', e)));
  return { ok: true, ...result };
}

/** The score by email: at most one per lead per day (sendOnce keys on lead, sequence and step). */
export async function sendScoreEmail(rt: Runtime, lead: Lead, r: ReturnType<typeof scoreDataQuiz>) {
  const { sendOnce } = await import('../live/mail');
  const { safeFirstName } = await import('../lib/text');
  const day = Math.floor(Date.now() / 86_400_000);
  return sendOnce(rt, lead, 'data-quiz', day, 'data_quiz_score', scoreEmail(safeFirstName(lead.first_name) ?? 'there', r, rt.origin), { unsubscribe: true });
}

export function scoreEmail(name: string, r: ReturnType<typeof scoreDataQuiz>, origin: string) {
  const gaps = r.gaps.map((g) => `${g.title}: ${g.fix}`);
  const n = gaps.length > 1 ? 'two gaps' : 'gap';
  // The result page ends on the same question, by the same tiers: the quiz scores the data, the call answers this.
  const price = r.tier.id === 'goldmine' || r.tier.id === 'hidden';
  return {
    subject: `Your Data Value Score: ${r.score}/100 (${r.tier.name})`,
    preheader: `Would AI companies pay for your data? ${gaps.length ? `Your score, and the ${n} to close first.` : 'Your score, and what to do next.'}`,
    heading: `${r.score}/100 · ${r.tier.name}`,
    paras: [
      `Hi ${name},`,
      r.tier.line,
      ...(gaps.length ? [`The ${n} to close first:`, ...gaps] : []),
      "The play Josh Li teaches: license the data you already hold, buy competitors with no money down using debt, seller finance and seller rollover, then recapitalize each deal with its data.",
      `You're on the list for his free training, The Data Dividend, and we'll email the date. What it covers: ${origin}/data-recap`,
      'Your score is an indicator of how licensable your data looks, not a valuation or an offer. If you didn’t take the quiz, ignore this email.',
      price ? "A quiz can't tell you how much AI companies would pay. That depends on your records, your consents and the buyer."
        : "A quiz can't tell you who to buy first. That depends on your area, your industry and who’s ready to sell.",
    ],
    button: { label: "Talk to Josh's team", href: `${origin}/apply` },
  };
}
