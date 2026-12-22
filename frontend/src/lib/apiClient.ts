import type {
  AblationCaseInput,
  AblationResponse,
  AuditRunRequest,
  ByokCredentials,
  DecisionRequest,
  DecisionResult,
  FormalProofCertificate,
  HealthResponse,
  PolicyPreset,
  PolicyVersionDetail,
  PresetsResponse,
  RepairRunRequest,
  RunDetail,
  RunStartResponse,
} from '../types/api';

export class ApiError extends Error {
  readonly status: number;
  readonly retryAfterSeconds: number | null;

  constructor(status: number, message: string, retryAfterSeconds: number | null = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.retryAfterSeconds = retryAfterSeconds;
  }
}

export interface ApiClient {
  readonly baseUrl: string;
  getHealth(): Promise<HealthResponse>;
  listPresets(): Promise<PolicyPreset[]>;
  startAudit(req: AuditRunRequest, byok?: ByokCredentials | null): Promise<RunStartResponse>;
  startRepair(req: RepairRunRequest, byok?: ByokCredentials | null): Promise<RunStartResponse>;
  getRun(runId: string): Promise<RunDetail>;
  getPolicyVersion(policyId: string, versionId: string): Promise<PolicyVersionDetail>;
  getCertificate(policyId: string, versionId: string): Promise<FormalProofCertificate>;
  decide(policyId: string, req: DecisionRequest): Promise<DecisionResult>;
  ablate(
    policyId: string,
    req: { version_id?: string | null; cases?: AblationCaseInput[] | null },
    byok?: ByokCredentials | null,
  ): Promise<AblationResponse>;
}

function normalizeBaseUrl(baseUrl: string): string {
  return baseUrl.replace(/\/+$/, '');
}

function buildHeaders(byok?: ByokCredentials | null, hasBody = false): Record<string, string> {
  const headers: Record<string, string> = {};
  if (hasBody) {
    headers['Content-Type'] = 'application/json';
  }
  const trimmedKey = byok?.apiKey.trim() ?? '';
  if (trimmedKey.length > 0) {
    headers['X-LLM-API-Key'] = trimmedKey;
    headers['X-LLM-Provider'] = byok?.provider ?? 'gemini';
  }
  return headers;
}

async function parseError(resp: Response): Promise<ApiError> {
  const retryHeader = resp.headers.get('Retry-After');
  const parsedRetry = retryHeader ? Number.parseInt(retryHeader, 10) : Number.NaN;
  const retryAfter = Number.isFinite(parsedRetry) && parsedRetry > 0 ? parsedRetry : null;
  let message = `Request failed with HTTP ${resp.status}`;
  try {
    const data: unknown = await resp.json();
    if (typeof data === 'object' && data !== null && 'detail' in data) {
      const detail = (data as { detail: unknown }).detail;
      if (typeof detail === 'string') {
        message = detail;
      } else if (Array.isArray(detail)) {
        message = detail
          .map((item) =>
            typeof item === 'object' && item !== null && 'msg' in item
              ? String((item as { msg: unknown }).msg)
              : String(item),
          )
          .join('; ');
      }
    }
  } catch {
    // Keep fallback status message when response body is not JSON
  }
  return new ApiError(resp.status, message, retryAfter);
}

export function createApiClient(
  baseUrl = '',
  fetchImpl: typeof fetch = (...args) => fetch(...args),
): ApiClient {
  const root = normalizeBaseUrl(baseUrl);

  async function requestJson<T>(
    path: string,
    init: RequestInit = {},
  ): Promise<T> {
    const resp = await fetchImpl(`${root}${path}`, init);
    if (!resp.ok) {
      throw await parseError(resp);
    }
    return (await resp.json()) as T;
  }

  return {
    baseUrl: root,
    getHealth: () => requestJson<HealthResponse>('/health'),
    listPresets: async () => {
      const data = await requestJson<PresetsResponse>('/api/v1/presets');
      return data.presets;
    },
    startAudit: (req, byok) =>
      requestJson<RunStartResponse>('/api/v1/runs/audit', {
        method: 'POST',
        headers: buildHeaders(byok, true),
        body: JSON.stringify(req),
      }),
    startRepair: (req, byok) =>
      requestJson<RunStartResponse>('/api/v1/runs/repair', {
        method: 'POST',
        headers: buildHeaders(byok, true),
        body: JSON.stringify(req),
      }),
    getRun: (runId) => requestJson<RunDetail>(`/api/v1/runs/${encodeURIComponent(runId)}`),
    getPolicyVersion: (policyId, versionId) =>
      requestJson<PolicyVersionDetail>(
        `/api/v1/policies/${encodeURIComponent(policyId)}/versions/${encodeURIComponent(versionId)}`,
      ),
    getCertificate: (policyId, versionId) =>
      requestJson<FormalProofCertificate>(
        `/api/v1/policies/${encodeURIComponent(policyId)}/versions/${encodeURIComponent(versionId)}/certificate`,
      ),
    decide: (policyId, req) =>
      requestJson<DecisionResult>(`/api/v1/policies/${encodeURIComponent(policyId)}/decide`, {
        method: 'POST',
        headers: buildHeaders(null, true),
        body: JSON.stringify(req),
      }),
    ablate: (policyId, req, byok) =>
      requestJson<AblationResponse>(`/api/v1/policies/${encodeURIComponent(policyId)}/ablate`, {
        method: 'POST',
        headers: buildHeaders(byok, true),
        body: JSON.stringify(req),
      }),
  };
}
