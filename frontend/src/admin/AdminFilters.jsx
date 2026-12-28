import { Search } from "lucide-react";

export default function AdminFilters({ list, filters, placeholder }) {
  return (
    <div className="admin-filters">
      <form className="admin-search" key={list.search} onSubmit={(event) => {
        event.preventDefault();
        list.setSearch(new FormData(event.currentTarget).get("search").trim());
      }}>
        <input type="search" name="search" defaultValue={list.search} aria-label={placeholder} placeholder={placeholder} />
        <button type="submit" className="admin-button admin-button-secondary"><Search size={17} aria-hidden="true" /> Cari</button>
      </form>
      {filters && <label className="admin-filter-label">
        Status
        <select value={list.status} onChange={(event) => list.setStatus(event.target.value)}>
          {filters.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </label>}
    </div>
  );
}
