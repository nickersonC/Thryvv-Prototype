import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  generateTokenForCompany,
  getCompanyOptions,
} from "../services/api/auth.api";

const DEV_OPTION_VALUE = "__dev_bypass__";
const DEV_BYPASS_ENABLED =
  import.meta.env.DEV || import.meta.env.VITE_DEV_BYPASS_AUTH === "true";

const Login = () => {
  const navigate = useNavigate();
  const [companies, setCompanies] = useState([]);
  const [selectedCompany, setSelectedCompany] = useState("");
  const [msg, setMsg] = useState("Loading companies...");

  const canSubmit = useMemo(() => Boolean(selectedCompany), [selectedCompany]);

  useEffect(() => {
    const existingToken = localStorage.getItem("token");
    const existingCompany = localStorage.getItem("companyId");
    if (existingToken && existingCompany) {
      navigate("/", { replace: true });
    }
  }, [navigate]);

  useEffect(() => {
    const loadCompanies = async () => {
      try {
        const options = await getCompanyOptions();
        setCompanies(options);
        if (options.length > 0) {
          setSelectedCompany(String(options[0].id));
        }
        setMsg("Choose company and continue.");
      } catch {
        setMsg("Unable to load companies. Refresh and try again.");
      }
    };
    loadCompanies();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!canSubmit) {
      setMsg("Company is required.");
      return;
    }

    if (DEV_BYPASS_ENABLED && selectedCompany === DEV_OPTION_VALUE) {
      localStorage.setItem("token", "dev-token");
      localStorage.setItem("companyId", "0");
      localStorage.setItem("companyName", "Dev Mode");
      setMsg("Dev mode enabled. Redirecting...");
      navigate("/", { replace: true });
      return;
    }

    try {
      const auth = await generateTokenForCompany(selectedCompany);
      localStorage.setItem("token", auth.token);
      localStorage.setItem("companyId", String(auth.company_id));
      localStorage.setItem("companyName", auth.company_name);
      setMsg("Generated token. Redirecting...");
      navigate("/", { replace: true });
    } catch {
      setMsg("Unable to generate company token.");
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "grid",
        placeItems: "center",
        padding: "2rem",
        background: "#f8fafc",
      }}
    >
      <form
        onSubmit={handleSubmit}
        style={{
          width: "min(460px, 95vw)",
          background: "#fff",
          border: "1px solid #e2e8f0",
          borderRadius: "12px",
          padding: "1.25rem",
        }}
      >
        <h2 style={{ marginTop: 0 }}>Thryvv Admin Login</h2>
        <p style={{ marginTop: 0, color: "#475569" }}>
          Select your company to sign in.
        </p>

        <label
          htmlFor="company"
          style={{ display: "block", marginBottom: "0.35rem" }}
        >
          Company
        </label>
        <select
          id="company"
          value={selectedCompany}
          onChange={(e) => setSelectedCompany(e.target.value)}
          style={{
            display: "block",
            width: "100%",
            marginBottom: "0.9rem",
            padding: "0.6rem",
          }}
        >
          {DEV_BYPASS_ENABLED && (
            <option value={DEV_OPTION_VALUE}>Dev (Skip login)</option>
          )}
          {companies.length === 0 && (
            <option value="">No companies found</option>
          )}
          {companies.map((company) => (
            <option key={company.id} value={company.id}>
              {company.name}
            </option>
          ))}
        </select>

        <button
          type="submit"
          style={{ padding: "0.6rem 1rem" }}
          disabled={!canSubmit}
        >
          Continue
        </button>
      </form>
      <p style={{ color: "#334155" }}>{msg}</p>
    </div>
  );
};
export default Login;
