function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Testers export')
    .addItem('Export NEW testers (not yet added)', 'exportNew')
    .addItem('Export ALL testers', 'exportAll')
    .addSeparator()
    .addItem('Mark all as added on Play', 'markAllAdded')
    .addSeparator()
    .addItem('Set up auto-email + daily digest (run once)', 'setupAutomation')
    .addToUi();
}

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  return ss.getSheetByName('Form Responses 1') || ss.getSheets()[0];
}

function emailCol_(header) {
  for (var i = 0; i < header.length; i++) {
    if (String(header[i]).toLowerCase().indexOf('email') > -1) return i;
  }
  return header.length - 1;
}

function addedCol_(sh, header) {
  for (var i = 0; i < header.length; i++) {
    if (String(header[i]).toLowerCase().indexOf('added') > -1) return i;
  }
  var col = header.length;
  sh.getRange(1, col + 1).setValue('Added?');
  return col;
}

function ensureTracking_() {
  var sh = sheet_();
  var header = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  var ac = addedCol_(sh, header);
  var last = sh.getLastRow();
  if (last >= 2) sh.getRange(2, ac + 1, last - 1, 1).insertCheckboxes();
  return ac;
}

function getTesters_(onlyNew) {
  var sh = sheet_();
  var last = sh.getLastRow();
  if (last < 2) return [];
  var header = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  var ec = emailCol_(header);
  var ac = addedCol_(sh, header);
  var data = sh.getRange(2, 1, last - 1, sh.getLastColumn()).getValues();
  var seen = {}, out = [];
  for (var r = 0; r < data.length; r++) {
    var e = String(data[r][ec] || '').trim();
    if (!e || e.indexOf('@') < 0) continue;
    var added = data[r][ac] === true || String(data[r][ac]).toLowerCase() === 'true';
    if (onlyNew && added) continue;
    var key = e.toLowerCase();
    if (seen[key]) continue;
    seen[key] = true;
    out.push(e);
  }
  return out;
}

function exportNew() { showExport_(true); }
function exportAll() { showExport_(false); }

function showExport_(onlyNew) {
  var emails = getTesters_(onlyNew);
  var csv = 'email\n' + emails.join('\n');
  var list = emails.join(', ');
  var b64 = Utilities.base64Encode(csv, Utilities.Charset.UTF_8);
  var n = emails.length;
  var safe = list.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  var label = onlyNew ? 'new (not-yet-added)' : 'total';
  var html =
    '<div style="font-family:Arial,sans-serif;padding:4px 2px">' +
    '<p style="margin:0 0 12px;font-size:13px;color:#444">' + n + ' ' + label + ' tester email' + (n === 1 ? '' : 's') + '. Add them on Google Play with either option, then run "Mark all as added".</p>' +
    '<a download="testers.csv" href="data:text/csv;base64,' + b64 + '" style="display:inline-block;background:#12926a;color:#fff;text-decoration:none;font-weight:bold;padding:10px 16px;border-radius:8px;font-size:14px">Download testers.csv</a>' +
    '<p style="margin:18px 0 6px;font-size:12px;color:#444">Or copy a comma-separated list to paste into Play&rsquo;s &ldquo;Add email addresses&rdquo; box:</p>' +
    '<textarea id="t" readonly style="width:100%;height:120px;box-sizing:border-box;font-family:monospace;font-size:12px;padding:8px;border:1px solid #ccc;border-radius:6px">' + safe + '</textarea>' +
    '<button onclick="var a=document.getElementById(\'t\');a.select();document.execCommand(\'copy\');this.textContent=\'Copied!\'" style="margin-top:8px;background:#eef2f6;border:1px solid #ccc;border-radius:8px;padding:8px 14px;font-size:13px;cursor:pointer">Copy list</button>' +
    '</div>';
  SpreadsheetApp.getUi().showModalDialog(HtmlService.createHtmlOutput(html).setWidth(470).setHeight(380), 'Export testers');
}

function markAllAdded() {
  var sh = sheet_();
  var last = sh.getLastRow();
  if (last < 2) return;
  var header = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  var ec = emailCol_(header);
  var ac = addedCol_(sh, header);
  var data = sh.getRange(2, 1, last - 1, sh.getLastColumn()).getValues();
  var vals = [];
  for (var r = 0; r < data.length; r++) {
    var e = String(data[r][ec] || '').trim();
    vals.push([(e && e.indexOf('@') > -1) ? true : data[r][ac]]);
  }
  sh.getRange(2, ac + 1, vals.length, 1).setValues(vals);
  SpreadsheetApp.getActiveSpreadsheet().toast('Marked ' + vals.length + ' rows as added on Play.', 'Testers', 4);
}

function sendConfirmation(e) {
  try {
    var email = '';
    if (e && e.namedValues) {
      for (var k in e.namedValues) {
        if (k.toLowerCase().indexOf('email') > -1) { email = String(e.namedValues[k][0] || '').trim(); break; }
      }
    }
    if (!email || email.indexOf('@') < 0) return;
    var subject = "You're on the list - Chris Baker's Android beta";
    var body =
      "Hi, and thanks for signing up to test my Android apps!\n\n" +
      "I'll add your Google account to the closed tests (usually within a day), then send you the opt-in links. After that: tap a link, install from Google Play, and keep the app installed for about 14 days. That's all Google needs.\n\n" +
      "Browse all the apps any time:\n" +
      "https://chrisbakerapps.com/beta-swap/\n\n" +
      "Building your own app? Just reply with your test link and I'll sign up for yours too.\n\n" +
      "Thanks again,\n" +
      "Chris Baker\n" +
      "https://chrisbakerapps.com";
    GmailApp.sendEmail(email, subject, body, { name: 'Chris Baker' });
  } catch (err) { }
}

function dailyDigest() {
  var sh = sheet_();
  var last = sh.getLastRow();
  var to = Session.getEffectiveUser().getEmail();
  if (!to) return;
  var header = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  var ec = emailCol_(header);
  var since = new Date().getTime() - 24 * 60 * 60 * 1000;
  var fresh = [];
  if (last >= 2) {
    var data = sh.getRange(2, 1, last - 1, sh.getLastColumn()).getValues();
    for (var r = 0; r < data.length; r++) {
      var ts = data[r][0];
      var t = (ts instanceof Date) ? ts.getTime() : new Date(ts).getTime();
      if (t >= since) {
        var em = String(data[r][ec] || '').trim();
        if (em) fresh.push(em);
      }
    }
  }
  var total = Math.max(0, last - 1);
  var subject = 'Beta signups: ' + fresh.length + ' new in the last 24h (' + total + ' total)';
  var body =
    (fresh.length ? ('New in the last 24 hours:\n' + fresh.join('\n')) : 'No new signups in the last 24 hours.') +
    '\n\nTotal signups so far: ' + total +
    '\n\nAdd them from the sheet (Testers export menu):\n' + SpreadsheetApp.getActiveSpreadsheet().getUrl();
  MailApp.sendEmail(to, subject, body);
}

function setupAutomation() {
  ensureTracking_();
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var triggers = ScriptApp.getProjectTriggers();
  var hasForm = false, hasDaily = false;
  for (var i = 0; i < triggers.length; i++) {
    var fn = triggers[i].getHandlerFunction();
    if (fn === 'sendConfirmation') hasForm = true;
    if (fn === 'dailyDigest') hasDaily = true;
  }
  if (!hasForm) ScriptApp.newTrigger('sendConfirmation').forSpreadsheet(ss).onFormSubmit().create();
  if (!hasDaily) ScriptApp.newTrigger('dailyDigest').timeBased().atHour(8).everyDays(1).create();
  ss.toast('Automation is ON: tester confirmation emails + 8am daily digest.', 'Testers', 6);
}
