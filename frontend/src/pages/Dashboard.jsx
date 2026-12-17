
import { useState } from "react";
import { searchCards } from "../api/client";
import SearchBar from "../components/SearchBar";
import CardDisplay from "../components/CardDisplay";

function Dashboard() {
  const [search, setSearch] = useState("");
  const [cards, setCards] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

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
    <main>
      <h1>Pokémon Market Analytics</h1>
      <p>Search cards and explore their market data.</p>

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
        <p>Search for a Pokémon card to get started.</p>
      )}
    </main>
  );
}

export default Dashboard;
