import type { Runtime } from '../app';
import type { VisitorCtx } from '../lib/identity';
import { newId, newRefCode } from '../lib/ids';
import { cleanName, getLead, getLeadByEmail, linkVisitor, validateEmail } from '../funnel/leads';
import { ApplicationError, attributionFor } from '../funnel/application';
import { identityFromLead, identityFromVisitor, track } from '../tracking/track';

/** The Data Dividend page (/data-recap): a free training on licensing a business's data and seller-financed roll-ups. */
export const PATH = '/data-recap';
export const TAG = 'data-recap:interest';
const NEW_LEADS_PER_IP_HOUR = 8;

/**
 * POST /api/data-recap: the interest list. No session exists yet, so it takes a first name and email, creates the
 * lead (or matches it by email without changing its details: anyone can type anyone's address) and tags it, so
 * Funnel HQ can email the date when the first session is set. Only a lead this form created is linked to this browser.
 */
export async function dataRecapSignup(rt: Runtime, v: VisitorCtx, body: Record<string, unknown>) {
  const firstName = cleanName(body.first_name);
  const emailCheck = validateEmail(body.email);
  if (!firstName) throw new ApplicationError('Please enter your first name', 'first_name');
  if (!emailCheck) throw new ApplicationError('Please enter a valid email address', 'email');
  if (emailCheck.disposable) throw new ApplicationError('Please use your real email address — the date and your link go there', 'email');
  const { overLimit } = await import('../lib/ratelimit');
  if (await overLimit(rt.env, `data-recap:${v.ip ?? 'unknown'}`, NEW_LEADS_PER_IP_HOUR)) {
    throw new ApplicationError('Too many sign-ups from this connection. Please try again in an hour.', undefined, 429);
  }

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
  await rt.env.DB.prepare("INSERT OR IGNORE INTO lead_tags (lead_id, tag, source, created_at) VALUES (?, ?, 'data-recap', ?)").bind(lead.id, TAG, now).run();

  const id = newLead ? identityFromVisitor(v, null, lead.id) : await identityFromLead(rt.env, lead.id);
  await track(rt, id, { name: 'data_recap_signup', source: 'server', path: PATH, props: { new_lead: newLead } });
  return { ok: true };
}
