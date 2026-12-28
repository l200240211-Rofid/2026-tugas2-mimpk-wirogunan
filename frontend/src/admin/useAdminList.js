import { useSearchParams } from "react-router-dom";
import useAdminQuery from "./useAdminQuery";

export default function useAdminList(endpoint, filterField = "status", queryOptions) {
  const [params, setParams] = useSearchParams();
  const page = Number(params.get("page")) || 1;
  const status = params.get("status") || "";
  const search = params.get("search") || "";
  const requestParams = new URLSearchParams({ page, [filterField]: status, search });
  const query = useAdminQuery(`${endpoint}?${requestParams}`, queryOptions);

  function update(next) {
    const updated = { page, status, search, ...next };
    setParams(Object.fromEntries(Object.entries(updated).filter(([, value]) => Boolean(value))), { replace: true });
  }

  return {
    ...query, page, status, search,
    setPage: (value) => update({ page: value }),
    setStatus: (value) => update({ status: value, page: 1 }),
    setSearch: (value) => update({ search: value, page: 1 }),
  };
}
