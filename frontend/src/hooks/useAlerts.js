import { useApiData } from "./useApiData";
import { getAlerts } from "../services/alertService";

export function useAlerts() {
  return useApiData(getAlerts, []);
}