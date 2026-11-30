"""The public renderer identifies editions by snapshot date, never ISO week."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_static_renderer_uses_snapshot_day_not_week():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is required to exercise the static renderer")
    script = r'''
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const root = 'general-theme-tracker';
const html = fs.readFileSync(`${root}/index.html`, 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const published = JSON.parse(fs.readFileSync(`${root}/data/latest.json`, 'utf8'));

async function render(snapshotDate) {
  const elements = new Map();
  const document = { title: '', getElementById(id) {
    if (!elements.has(id)) elements.set(id, {style: {}});
    return elements.get(id);
  }};
  const edition = {...published, snapshot_date: snapshotDate};
  await vm.runInNewContext(script.replace("fetch('./data/latest.json')", "return fetch('./data/latest.json')"), {
    document, fetch: async () => ({ok: true, json: async () => edition}),
  });
  const banner = elements.get('datebanner').innerHTML;
  assert.equal(elements.get('app').style.display, 'block');
  assert.equal(document.title, `Thematic Tracker // ${snapshotDate}`);
  assert.match(banner, new RegExp(`Snapshot ${snapshotDate}`));
  assert.match(banner, /Data as of .*\d{4}-\d{2}-\d{2} \d{2}:\d{2}Z/);
  assert.match(banner, /Today \(Toronto\)/);
  assert.equal(elements.get('regime-kicker').textContent, `Market Regime · ${snapshotDate}`);
  assert.equal(elements.get('archive-kicker').textContent, `Archive · Source library · ${snapshotDate}`);
  for (const value of [document.title, banner, elements.get('regime-kicker').textContent]) {
    assert.doesNotMatch(value, /\bWeek\b|\d{4}-W\d{2}/);
  }
}
(async () => {
  await render('2026-10-27');
  await render('2026-10-29');
})().catch(e => { console.error(e); process.exitCode = 1; });
'''
    subprocess.run([node, "-e", script], cwd=ROOT, check=True)
