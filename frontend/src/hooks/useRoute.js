import { useApiData } from "./useApiData";
import { getRoute } from "../services/routeService";
export function useRoute(shipmentId) {
  return useApiData(() => getRoute(shipmentId), [shipmentId], !shipmentId);
}
