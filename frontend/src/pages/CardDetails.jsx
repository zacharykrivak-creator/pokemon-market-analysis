
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import {
  getCard,
  getPriceHistory,
  getPriceSummary,
} from "../api/client";
import { CONDITIONS, RANGES } from "../constants";
import PriceChart from "../components/PriceChart";

function CardDetails() {
  const { cardId } = useParams();

  const [card, setCard] = useState(null);
  const [error, setError] = useState("");

  // Price history state
  const [condition, setCondition] = useState(CONDITIONS[0]);
  const [range, setRange] = useState(30);
  const [history, setHistory] = useState([]);
  const [summary, setSummary] = useState(null);
  const [priceLoading, setPriceLoading] = useState(false);
  const [priceError, setPriceError] = useState("");

  // Fetch card details
  useEffect(() => {
    async function loadCard() {
      try {
        setError("");
        const result = await getCard(cardId);
        setCard(result);
      } catch (err) {
        setError(err.message);
      }
    }

    loadCard();
  }, [cardId]);

  // Fetch price history and summary when filters change
  useEffect(() => {
    let cancelled = false;

    async function fetchPrices() {
      setPriceLoading(true);
      setPriceError("");

      try {
        const filters = {
          days: range,
          condition: condition.condition,
          gradingCompany: condition.gradingCompany,
          grade: condition.grade,
        };

        const [historyData, summaryData] = await Promise.all([
          getPriceHistory(cardId, filters),
          getPriceSummary(cardId, filters),
        ]);

        if (!cancelled) {
          setHistory(historyData);
          setSummary(summaryData);
        }
      } catch (err) {
        if (!cancelled) {
          setPriceError(err.message);
          setHistory([]);
          setSummary(null);
        }
      } finally {
        if (!cancelled) {
          setPriceLoading(false);
        }
      }
    }

    fetchPrices();

    return () => {
      cancelled = true;
    };
  }, [cardId, condition, range]);

  if (error) return <p>{error}</p>;
  if (!card) return <p>Loading card...</p>;

  return (
    <main>
      {/* Existing card information */}
      <h1>{card.name}</h1>

      {card.image_url && (
        <img src={card.image_url} alt={card.name} />
      )}

      <p>Set: {card.set_name}</p>
      <p>Number: {card.number}</p>
      <p>Rarity: {card.rarity || "Unknown"}</p>
      <p>Source: {card.source}</p>

      <hr />

      {/* Price History Section */}
      <section>
        <h2>Price History</h2>

        {/* Condition Dropdown */}
        <label htmlFor="condition">Condition: </label>

        <select
          id="condition"
          value={CONDITIONS.indexOf(condition)}
          onChange={(e) =>
            setCondition(CONDITIONS[Number(e.target.value)])
          }
        >
          {CONDITIONS.map((option, index) => (
            <option key={option.label} value={index}>
              {option.label}
            </option>
          ))}
        </select>

        {/* Date Range Buttons */}
        <div className="range-buttons">
          {RANGES.map((option) => (
            <button
              key={option.label}
              onClick={() => setRange(option.days)}
              className={range === option.days ? "active" : ""}
            >
              {option.label}
            </button>
          ))}
        </div>

        {/* Loading State */}
        {priceLoading && <p>Loading price history...</p>}

        {/* Error State */}
        {priceError && <p className="error">{priceError}</p>}

        {/* Price Summary */}
        {!priceLoading && !priceError && summary && (
          <div className="price-summary">
            <div>
              <h4>Current Price</h4>
              <p>${summary.currentPrice}</p>
            </div>

            <div>
              <h4>Price Change</h4>
              <p>{summary.percentChange}%</p>
            </div>

            <div>
              <h4>Median Price</h4>
              <p>${summary.medianPrice}</p>
            </div>
          </div>
        )}

        {/* Sample Data Badge */}
        {!priceLoading &&
          !priceError &&
          history.some((row) => row.source === "sample") && (
            <span className="sample-badge">
              Sample data
            </span>
          )}

        {/* Price Chart */}
        {!priceLoading && !priceError && (
          <PriceChart
            history={history}
            title={`${card.name} Price History`}
          />
        )}
      </section>
    </main>
  );
}

export default CardDetails;
