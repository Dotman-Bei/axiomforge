export function buildDecideCurl(
  origin: string,
  policyId: string,
  payload: Record<string, unknown>,
  versionId?: string,
): string {
  const cleanOrigin = origin.replace(/\/+$/, '');
  const body: Record<string, unknown> = versionId
    ? { version_id: versionId, payload }
    : { payload };
  const escapedJson = JSON.stringify(body).replace(/'/g, "'\\''");
  return `curl -sS -X POST '${cleanOrigin}/api/v1/policies/${encodeURIComponent(policyId)}/decide' -H 'Content-Type: application/json' -d '${escapedJson}'`;
}
