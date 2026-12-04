import { test, expect } from "@playwright/test";

const CHAT_ROUTE = "**/api/v1/ext/chat";

test.describe("browser assistant interaction contract", () => {
  test("opens the assistant and renders a mocked answer", async ({ page }) => {
    await page.route(CHAT_ROUTE, async (route) => {
      const request = route.request().postDataJSON();
      expect(request).toMatchObject({ chatInput: "Which platforms are supported?" });
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          answer: "The reviewed sample documentation lists Windows 11 and Windows 10 22H2.",
          sources: [{ source_id: "NS-DOC-001", title: "Supported operating systems" }],
        }),
      });
    });

    await page.goto("/");
    await page.getByRole("button", { name: "Open assistant" }).click();
    const panel = page.getByTestId("assistant-panel");
    await expect(panel).toBeVisible();
    await panel.getByRole("textbox", { name: "Ask a question" }).fill("Which platforms are supported?");
    await panel.getByRole("button", { name: "Send message" }).click();
    await expect(panel.getByText(/Windows 11 and Windows 10 22H2/)).toBeVisible();
  });

  test("shows a recoverable error when the chat API fails", async ({ page }) => {
    await page.route(CHAT_ROUTE, (route) => route.fulfill({
      status: 503,
      contentType: "application/json",
      body: JSON.stringify({ detail: "Temporary test outage" }),
    }));

    await page.goto("/");
    await page.getByRole("button", { name: "Open assistant" }).click();
    const panel = page.getByTestId("assistant-panel");
    await panel.getByRole("textbox", { name: "Ask a question" }).fill("Test service failure");
    await panel.getByRole("button", { name: "Send message" }).click();
    await expect(panel.getByTestId("assistant-error")).toBeVisible();
  });
});
