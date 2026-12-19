
import { useState, useEffect } from "react";
import { searchCards } from "../api/client";
import SearchBar from "../components/SearchBar";
import CardDisplay from "../components/CardDisplay";
import StatCard from "../components/StatCard";
import CardList from "../components/CardList";
import { getDashboard } from "../api/client";

function Dashboard() {
  const [search, setSearch] = useState("");
  const [cards, setCards] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [dashboard, setDashboard] = useState(null);
  const [dashboardLoading, setDashboardLoading] = useState(true);

  useEffect(() => {
    async function loadDashboard() {
      try {
        const data = await getDashboard();
        setDashboard(data);
      } catch (err) {
        console.error("Dashboard error:", err);
      } finally {
        setDashboardLoading(false);
      }
    }

    loadDashboard();
  }, []);

  async function handleSearch() {
    if (!search.trim()) return;

    setLoading(true);
    setError("");

    try {
      const results = await searchCards(search);
      setCards(results);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="dashboard">
      <h1>Pokémon Market Analytics</h1>
      <p>Track Pokémon card prices and market movements.</p>

      {dashboardLoading ? (
        <p>Loading dashboard...</p>
      ) : dashboard && (
        <>
          <div className="dashboard-grid">
            <StatCard
              label="Cards Tracked"
              value={dashboard.total_cards}
            />
            <StatCard
              label="Price Records"
              value={dashboard.total_price_records}
            />
          </div>

          <div className="dashboard-grid">
            <section className="dashboard-section">
              <h2>Most Valuable</h2>
              <CardList cards={dashboard.most_valuable || []} />
            </section>

            <section className="dashboard-section">
              <h2>Biggest Gainers</h2>
              <CardList cards={dashboard.gainers || []} />
            </section>

            <section className="dashboard-section">
              <h2>Biggest Losers</h2>
              <CardList cards={dashboard.losers || []} />
            </section>

            <section className="dashboard-section">
              <h2>Recently Updated</h2>
              <CardList cards={dashboard.recently_updated || []} />
            </section>
          </div>
        </>
      )}

      <section className="dashboard-section">
        <h2>Search Pokémon Cards</h2>

        <SearchBar
          search={search}
          setSearch={setSearch}
          onSearch={handleSearch}
        />

        {loading && <p>Searching...</p>}
        {error && <p>{error}</p>}

        <div className="card-grid">
          {cards.map((card) => (
            <CardDisplay key={card.id} card={card} />
          ))}
        </div>

        {!loading && cards.length === 0 && !error && (
          <p className="empty-state">
            Search for a Pokémon card to get started.
          </p>
        )}
      </section>
    </main>
  );
}

export default Dashboard;
