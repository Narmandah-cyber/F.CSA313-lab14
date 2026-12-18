import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: AI-ийн санал болгосон (self-healing) локатор — ChatGPT GPT-6.2-ийн 2-р санал
// (prompts/ajil3.md). AI-ийн 1-р санал getByRole нь доорх семантик тесттэй ижил тул
// харьцуулалт хийхийн тулд шинэ DOM-ийн бүтэц/атрибутад тулгуурласан засварыг сонгосон.
test(`self-healing локатор (AI) — ${DEMO}`, async ({ page }) => {
  // v1 дээр auth-form класс байхгүй тул унах нь хүлээгдэж буй үр дүн (results/pw-v1-healed.txt)
  test.fail(DEMO !== 'demo-v2.html', 'AI-ийн засвар зөвхөн v2-ийн DOM-д тааруулагдсан');
  await page.goto(pageUrl(DEMO));
  await page.locator('form.auth-form button[type="submit"]').click();
});

// Ажил 3: семантик локатор — хэрэглэгчийн харах үүрэг (button) ба нэр (Нэвтрэх)
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
