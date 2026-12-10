// Encrypts dist/index.html with the hub password, the way StatiCrypt does:
// the built page is AES-256-GCM encrypted and replaced by a small login page that
// decrypts it in the browser. Without the password the page source holds no readable content.
//
// The password is read from the HUB_PASSWORD environment variable. It is never stored in the repo.
// With no HUB_PASSWORD set (local work), the page is left as it is.
import { readFileSync, writeFileSync } from 'node:fs'
import { pbkdf2Sync, randomBytes, createCipheriv } from 'node:crypto'

const FILE = 'dist/index.html'
const ITERATIONS = 600000
const password = process.env.HUB_PASSWORD

if (!password) {
  // The public link must never go out unprotected. Preview and local builds may.
  if (process.env.VERCEL_ENV === 'production') {
    console.error('\n[encrypt] HUB_PASSWORD is not set. Refusing to publish the production page without a password.\n')
    process.exit(1)
  }
  console.warn('\n[encrypt] HUB_PASSWORD is not set. dist/index.html is NOT password protected.\n')
  process.exit(0)
}

const page = readFileSync(FILE, 'utf8')
const salt = randomBytes(16)
const iv = randomBytes(12)
const key = pbkdf2Sync(password, salt, ITERATIONS, 32, 'sha256')
const cipher = createCipheriv('aes-256-gcm', key, iv)
const data = Buffer.concat([cipher.update(page, 'utf8'), cipher.final(), cipher.getAuthTag()])
const b64 = (buffer) => buffer.toString('base64')

const login = `<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<title>MedSyn Design Hub</title>
<style>
@font-face{font-family:"Inter";src:url("/fonts/inter-variable.woff2") format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"Poppins";src:url("/fonts/poppins-latin-300-normal.woff2") format("woff2");font-weight:300;font-display:swap}
@font-face{font-family:"Poppins";src:url("/fonts/poppins-latin-600-normal.woff2") format("woff2");font-weight:600;font-display:swap}
*{box-sizing:border-box}
html,body{height:100%;margin:0}
body{font-family:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif;font-size:14px;line-height:20px;color:#141D28;background:#F7F9FB;display:flex;align-items:center;justify-content:center;padding:24px;-webkit-font-smoothing:antialiased}
.card{width:100%;max-width:380px;background:#fff;border:1px solid #E1E6ED;border-radius:16px;padding:32px;box-shadow:0 12px 16px -4px rgba(10,13,18,.08),0 4px 6px -2px rgba(10,13,18,.03)}
.brand{display:flex;align-items:center;gap:8px}
.word{font-family:"Poppins",sans-serif;font-weight:300;font-size:22px;color:#004F83;letter-spacing:-.01em}
.word b{font-weight:600;color:#009589}
h1{margin:24px 0 4px;font-size:20px;line-height:30px;font-weight:600}
p{margin:0;color:#4D5C6E}
label{display:block;margin:20px 0 6px;font-weight:500;color:#3A4756}
input{width:100%;height:44px;padding:0 12px;font:inherit;font-size:16px;color:#141D28;border:1px solid #CBD3DD;border-radius:8px;background:#fff}
input:focus{outline:2px solid #004F83;outline-offset:1px;border-color:#004F83}
input[aria-invalid="true"]{border-color:#C8232C}
button{width:100%;height:44px;margin-top:16px;border:0;border-radius:8px;background:#004F83;color:#fff;font:inherit;font-weight:600;cursor:pointer}
button:hover{background:#00416B}
button:disabled{opacity:.6;cursor:wait}
.err{min-height:20px;margin-top:8px;color:#C8232C}
</style>
</head>
<body>
<form class="card" id="form" autocomplete="off">
  <div class="brand"><img src="/favicon.svg" alt="" width="30" height="30"><span class="word">Med<b>Syn</b></span></div>
  <h1>Design Hub</h1>
  <p>Enter the password you were given to view the MedSyn designs.</p>
  <label for="pw">Password</label>
  <input id="pw" type="password" autocomplete="current-password" autofocus required>
  <div class="err" id="err" role="alert"></div>
  <button id="go" type="submit">View designs</button>
</form>
<script>
(function () {
  var SALT = "${b64(salt)}", IV = "${b64(iv)}", DATA = "${b64(data)}", ITER = ${ITERATIONS}, STORE = "medsyn-hub-key";
  function bytes(text) { var raw = atob(text), out = new Uint8Array(raw.length); for (var i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i); return out; }
  function b64(buffer) { var out = "", view = new Uint8Array(buffer); for (var i = 0; i < view.length; i++) out += String.fromCharCode(view[i]); return btoa(out); }
  function open(raw) {
    return crypto.subtle.importKey("raw", raw, "AES-GCM", false, ["decrypt"])
      .then(function (key) { return crypto.subtle.decrypt({ name: "AES-GCM", iv: bytes(IV) }, key, bytes(DATA)); })
      .then(function (plain) {
        try { sessionStorage.setItem(STORE, b64(raw)); } catch (e) {}
        var html = new TextDecoder().decode(plain);
        document.open(); document.write(html); document.close();
      });
  }
  function derive(password) {
    return crypto.subtle.importKey("raw", new TextEncoder().encode(password), "PBKDF2", false, ["deriveBits"])
      .then(function (base) { return crypto.subtle.deriveBits({ name: "PBKDF2", salt: bytes(SALT), iterations: ITER, hash: "SHA-256" }, base, 256); });
  }
  var form = document.getElementById("form"), field = document.getElementById("pw"), err = document.getElementById("err"), go = document.getElementById("go");
  // Stay signed in for this browser tab, so a refresh does not ask again.
  try { var saved = sessionStorage.getItem(STORE); if (saved) open(bytes(saved)).catch(function () { sessionStorage.removeItem(STORE); }); } catch (e) {}
  form.addEventListener("submit", function (event) {
    event.preventDefault(); err.textContent = ""; field.removeAttribute("aria-invalid"); go.disabled = true;
    derive(field.value).then(open).catch(function () {
      go.disabled = false; field.setAttribute("aria-invalid", "true"); field.select();
      err.textContent = "That password is not right. Try again.";
    });
  });
})();
</script>
</body>
</html>
`
writeFileSync(FILE, login)
console.log(`[encrypt] dist/index.html encrypted (${page.length} characters of page, PBKDF2 ${ITERATIONS} rounds, AES-256-GCM).`)
