import { useApiData } from "./useApiData";
import { getGraphNodes } from "../services/graphService";

export function useGraphNodes() {
  return useApiData(() => getGraphNodes(), []);
}
