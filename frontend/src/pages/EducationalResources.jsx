import { useState } from "react";
import { Link } from "react-router-dom";
import { categories, externalResources, filterResources } from "../data/educationalResources";
import "./EducationalResources.css";

export default function EducationalResources() {
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All topics");
  const results = filterResources(query, category);

  return (
    <main className="education-page">
      <Link to="/dashboard" className="back-button">Back to Dashboard</Link>
      <header className="education-header">
        <h1>Educational Resources</h1>
        <p>Learn the financial concepts behind the Defense Stock Market Predictor.</p>
      </header>
      <section aria-labelledby="glossary-heading">
        <h2 id="glossary-heading">Financial Glossary</h2>
        <div className="education-filters">
          <label htmlFor="education-search">Search financial concepts
            <input id="education-search" type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="e.g. inflation, volatility" />
          </label>
          <label htmlFor="education-category">Category
            <select id="education-category" value={category} onChange={(event) => setCategory(event.target.value)}>
              {["All topics", ...categories].map((name) => <option key={name}>{name}</option>)}
            </select>
          </label>
          <button className="secondary-button" type="button" onClick={() => { setQuery(""); setCategory("All topics"); }}>Clear filters</button>
        </div>
        <p role="status" className="education-count">{results.length} {results.length === 1 ? "topic" : "topics"} found.</p>
        {results.length === 0 && <p>No matching resources. Try another search or clear the filters.</p>}
        <div className="education-grid">
          {results.map((resource) => (
            <article className="education-card" key={resource.term}>
              <span className="education-category">{resource.category}</span>
              <h3>{resource.term}</h3>
              <p>{resource.description}</p>
            </article>
          ))}
        </div>
      </section>
      <section className="education-external" aria-labelledby="external-heading">
        <h2 id="external-heading">External Learning Resources</h2>
        <div className="education-grid">
          {externalResources.map((resource) => (
            <article className="education-card" key={resource.name}>
              <h3>{resource.name}</h3>
              <p>{resource.description}</p>
              <a href={resource.url} target="_blank" rel="noopener noreferrer">Visit {resource.name} (opens in a new tab)</a>
            </article>
          ))}
        </div>
      </section>
      <aside className="education-disclaimer" aria-label="Educational disclaimer">
        <strong>Educational disclaimer</strong>
        <p>This content is for educational purposes only and is not personalized investment advice. Predictions are estimates and do not guarantee future market performance.</p>
      </aside>
    </main>
  );
}
