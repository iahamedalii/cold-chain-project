import { useApiData } from "./useApiData";
import { getNearbyFacilities } from "../services/routeService";
export function useNearbyFacilities(shipmentId) {
  return useApiData(() => getNearbyFacilities(shipmentId), [shipmentId], !shipmentId);
}
