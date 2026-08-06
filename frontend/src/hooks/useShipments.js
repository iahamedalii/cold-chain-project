import { useApiData } from "./useApiData";
import { getShipments } from "../services/shipmentService";

export function useShipments() {
  return useApiData(getShipments, []);
}