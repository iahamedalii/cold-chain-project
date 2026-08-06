import { useApiData } from "./useApiData";
import { getDecision } from "../services/alertService";

export function useDecision(shipmentId) {
  return useApiData(() => getDecision(shipmentId), [shipmentId]);
}