import { useApiData } from "./useApiData";
import { getPredictionHistory } from "../services/predictionService";
export function usePredictionHistory(shipmentId) {
  return useApiData(() => getPredictionHistory(shipmentId), [shipmentId], !shipmentId);
}
