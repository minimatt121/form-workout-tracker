// Sends workout reminders. GET: the public key phones subscribe with. POST: send what is due (called every 5 minutes by the database).
// No login needed: a call can only send reminders that are already due, and each is marked as sent first.
import webpush from 'npm:web-push@3.6.7';
import { createClient } from 'npm:@supabase/supabase-js@2';

const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, apikey, content-type, x-client-info' };
const json = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status, headers: { ...cors, 'Content-Type': 'application/json' } });

async function keys() {
  const read = () => db.from('push_keys').select('public_key,private_key').maybeSingle();
  let r = await read();
  if (r.error) throw r.error;
  if (!r.data) {
    const k = webpush.generateVAPIDKeys();
    await db.from('push_keys').insert({ public_key: k.publicKey, private_key: k.privateKey });
    r = await read();
  }
  return r.data!;
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  try {
    const k = await keys();
    if (req.method === 'GET') return json({ key: k.public_key });
    const { data, error } = await db.rpc('reminders_claim');
    if (error) throw error;
    webpush.setVapidDetails('https://minimatt121.github.io/form-workout-tracker/', k.public_key, k.private_key);
    let sent = 0, gone = 0, failed = 0;
    await Promise.all((data ?? []).map(async (r: { endpoint: string; p256dh: string; auth: string; title: string }) => {
      try {
        await webpush.sendNotification({ endpoint: r.endpoint, keys: { p256dh: r.p256dh, auth: r.auth } }, JSON.stringify({ title: 'Time to train', body: (r.title || 'Your workout') + ' is on today.' }), { TTL: 3 * 3600, urgency: 'high' });
        sent++;
      } catch (e) {
        const code = (e as { statusCode?: number }).statusCode;
        if (code === 404 || code === 410) { gone++; await db.from('reminders').delete().eq('endpoint', r.endpoint); } else { failed++; console.error('push failed', code, String((e as Error).message).slice(0, 200)); }
      }
    }));
    return json({ sent, gone, failed });
  } catch (e) {
    console.error(e);
    return json({ error: 'failed' }, 500);
  }
});
