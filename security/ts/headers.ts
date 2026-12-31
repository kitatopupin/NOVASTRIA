export const REQUIRED_SECURITY_HEADERS = [
  "content-security-policy",
  "strict-transport-security",
  "x-content-type-options",
  "referrer-policy",
  "permissions-policy",
] as const;

export type SecurityHeader = (typeof REQUIRED_SECURITY_HEADERS)[number];

export function missingSecurityHeaders(
  responseHeaders: Readonly<Record<string, string>>,
): SecurityHeader[] {
  const present = new Set(
    Object.keys(responseHeaders).map((name) => name.toLowerCase()),
  );

  return REQUIRED_SECURITY_HEADERS.filter((name) => !present.has(name));
}
