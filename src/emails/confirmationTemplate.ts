// Colors match the site's light theme (src/global.css) in sRGB: email
// clients don't support OKLCH. Web fonts aren't reliable in email either, so
// the serif and mono stacks fall back to system fonts close to Suisse Works
// and Berkeley Mono.
const COLORS = {
    background: "#f8f8f8",
    ink: "#222222",
    muted: "#717171",
    divider: "#e5e5e5",
};

const SERIF = "Georgia, Cambria, 'Times New Roman', Times, serif";
const MONO = "Menlo, Monaco, Consolas, 'Courier New', monospace";

export const confirmationEmailTemplate = (token: string): string => {
    const confirmUrl = `https://flavienbonvin.com/newsletter/validate?token=${token}`;

    return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="color-scheme" content="light" />
  <title>Confirm your subscription</title>
</head>
<body style="margin: 0; padding: 0; background-color: ${COLORS.background}; font-family: ${SERIF};">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color: ${COLORS.background};">
    <tr>
      <td align="center" style="padding: 48px 16px;">

        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width: 560px;">

          <tr>
            <td style="padding-bottom: 20px; border-bottom: 1px solid ${COLORS.divider};">
              <span style="font-family: ${MONO}; font-size: 14px; font-weight: 500; color: ${COLORS.ink};">
                flavien bonvin
              </span>
            </td>
          </tr>

          <tr>
            <td style="padding-top: 40px; padding-bottom: 40px;">
              <p style="margin: 0 0 16px 0; font-family: ${MONO}; font-size: 11px; letter-spacing: 0.15em; text-transform: uppercase; color: ${COLORS.muted};">
                <span style="display: inline-block; width: 8px; height: 8px; margin-right: 10px; background-color: ${COLORS.ink}; vertical-align: middle;"></span>Newsletter
              </p>
              <p style="margin: 0 0 8px 0; font-size: 28px; font-weight: 700; color: ${COLORS.ink}; line-height: 1.15; letter-spacing: -0.02em;">
                One step left.
              </p>
              <p style="margin: 0 0 32px 0; font-size: 15px; font-style: italic; color: ${COLORS.muted}; line-height: 1.6;">
                Confirm your email to start receiving articles straight to your inbox.
              </p>

              <table role="presentation" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td style="border: 1px solid ${COLORS.ink};">
                    <a href="${confirmUrl}"
                       style="display: inline-block; padding: 12px 24px; font-family: ${MONO}; font-size: 11px; font-weight: 700; letter-spacing: 0.15em; text-transform: uppercase; color: ${COLORS.ink}; text-decoration: none;">
                      Confirm subscription
                    </a>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <tr>
            <td style="border-top: 1px solid ${COLORS.divider}; padding-top: 24px; padding-bottom: 8px;">
              <p style="margin: 0; font-family: ${MONO}; font-size: 11px; color: ${COLORS.muted}; line-height: 1.6;">
                Didn't sign up? You can safely ignore this email.<br />
                This link expires in 30 minutes.
              </p>
            </td>
          </tr>

          <tr>
            <td style="padding-top: 16px;">
              <p style="margin: 0 0 4px 0; font-family: ${MONO}; font-size: 11px; color: ${COLORS.muted};">
                If the button doesn't work, copy and paste this URL:
              </p>
              <p style="margin: 0; font-family: ${MONO}; font-size: 11px; color: ${COLORS.ink}; word-break: break-all;">
                ${confirmUrl}
              </p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>`;
};
