// Runs the calling part (shared with our other entry, Red Phone) beside home.
//   PHONE_PORT  public: only the phone company's callbacks, on secret addresses
//   DIAL_PORT   127.0.0.1 only: home posts { to, language, steps } and the
//               reply comes back when the call is over
// The phone company's key stays in the connector; this program never has it.
import http from 'node:http';
import { createPhone, readBody } from './phone.js';
import { plivo } from './providers/plivo.js';

const need = (name) => {
  if (!process.env[name]) throw new Error(`Set ${name}`);
  return process.env[name];
};
const phone = createPhone({
  provider: plivo({ gateway: need('PHONE_GATEWAY'), from: need('PHONE_FROM') }),
  publicUrl: need('PUBLIC_URL'),
  allowedNumbers: need('ALLOWED_NUMBERS').split(','),
  log: (message) => console.log(message)
});
const guard = (work) => (req, res) => work(req, res).catch((error) => {
  console.error(error.message);
  if (!res.headersSent) res.writeHead(500);
  res.end();
});

http.createServer(guard(async (req, res) => {
  if (!(await phone.handle(req, res))) res.writeHead(404).end();
})).listen(Number(process.env.PHONE_PORT || 8081), '0.0.0.0');

http.createServer(guard(async (req, res) => {
  const { to, language, steps } = JSON.parse(await readBody(req));
  const { answered, answer, seconds } = await phone.startCall({ to, language, steps }).done;
  res.writeHead(200, { 'content-type': 'application/json' }).end(JSON.stringify({ answered, answer, seconds }));
})).listen(Number(process.env.DIAL_PORT || 8082), '127.0.0.1');
