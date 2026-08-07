import { useApiData } from "./useApiData";
import { getSensorData } from "../services/shipmentService";
export function useSensorData(shipmentId) {
  return useApiData(() => getSensorData(shipmentId), [shipmentId], !shipmentId);
}
