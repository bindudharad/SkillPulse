import { createContext, useContext, useEffect, useState, useCallback } from "react";
import { fetchFilters } from "../api/client";

const FilterContext = createContext(null);

const INITIAL_FILTERS = {
  city: "",
  state: "",
  role: "",
  domain: "",
  work_mode: "",
};

export function FilterProvider({ children }) {
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [options, setOptions] = useState({
    cities: [],
    states: [],
    roles: [],
    domains: [],
    work_modes: [],
    experience_bands: [],
    date_filter_available: false,
    date_filter_note: "",
  });

  useEffect(() => {
    let active = true;
    fetchFilters()
      .then((res) => {
        if (active && res) setOptions(res);
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);

  const updateFilter = useCallback((key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
  }, []);

  const resetFilters = useCallback(() => {
    setFilters(INITIAL_FILTERS);
  }, []);

  return (
    <FilterContext.Provider value={{ filters, options, updateFilter, resetFilters }}>
      {children}
    </FilterContext.Provider>
  );
}

export function useFilters() {
  const ctx = useContext(FilterContext);
  if (!ctx) throw new Error("useFilters must be used inside FilterProvider");
  return ctx;
}
