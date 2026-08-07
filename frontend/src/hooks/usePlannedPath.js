import { useApiData } from "./useApiData";
import { getPlannedPath } from "../services/routeService";

export function usePlannedPath(shipmentId) {
  return useApiData(() => getPlannedPath(shipmentId), [shipmentId], !shipmentId);
}
