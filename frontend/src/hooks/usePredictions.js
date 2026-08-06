import { useApiData } from "./useApiData";
import { getPredictions } from "../services/predictionService";

export function usePredictions(shipmentId) {
  return useApiData(() => getPredictions(shipmentId), [shipmentId]);
}