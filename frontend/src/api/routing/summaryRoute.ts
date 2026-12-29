import { apiClient } from "../apiClient";
import { ApiResponse, SummaryType } from "../types";

/**
 * Get summary for a given ticker
 * @param ticker - The ticker symbol to get summary for
 * @returns The summary for the given ticker
 */
export const getSummary = async (
  ticker: string
): Promise<ApiResponse<SummaryType>> => {
  const response = await apiClient.get(`/summary/${ticker}`);
  const data = response.data;
  if (data.status === "error") {
    throw new Error(data.message || "Failed to fetch summary data");
  }

  // The backend returns the Gemini text inside a larger summary object, or
  // { error } in its place when no Gemini key is configured
  const text = data.summary?.news_summary;
  if (typeof text !== "string") {
    throw new Error(text?.error || "No summary available");
  }
  return { status: "success", data: { summary: text, ticker } };
};

