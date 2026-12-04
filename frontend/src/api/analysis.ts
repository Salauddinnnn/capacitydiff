import apiClient from "./client";

import type {
  AnalysisJob,
  AnalysisJobCreate,
  StartAnalysisResponse,
  ImpactReport,
} from "../types/analysis";

export async function createAnalysisJob(
  data: AnalysisJobCreate
): Promise<AnalysisJob> {
  const response = await apiClient.post<AnalysisJob>(
    "/jobs",
    data
  );

  return response.data;
}

export async function getAnalysisJobs(
  limit = 20,
  offset = 0
): Promise<AnalysisJob[]> {
  const response = await apiClient.get<AnalysisJob[]>(
    "/jobs",
    {
      params: { limit, offset },
    }
  );

  return response.data;
}

export async function getAnalysisJob(
  jobId: number
): Promise<AnalysisJob> {
  const response = await apiClient.get<AnalysisJob>(
    `/jobs/${jobId}`
  );

  return response.data;
}

export async function startAnalysis(
  jobId: number
): Promise<StartAnalysisResponse> {
  const response =
    await apiClient.post<StartAnalysisResponse>(
      `/jobs/${jobId}/start`
    );

  return response.data;
}

export async function getImpactReport(
  jobId: number
): Promise<ImpactReport> {
  const response = await apiClient.get<ImpactReport>(
    `/jobs/${jobId}/report`
  );

  return response.data;
}