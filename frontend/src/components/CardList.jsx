import { Link } from "react-router-dom";

function formatPrice(price) {
  if (price === null || price === undefined) {
    return "N/A";
  }

  return Number(price).toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
  });
}

function formatChange(change) {
  if (change === null || change === undefined) {
    return "N/A";
  }

  const value = Number(change);
  const sign = value > 0 ? "+" : "";

  return `${sign}${value.toFixed(2)}%`;
}

function CardList({ title, cards = [] }) {
  return (
    <section className="dashboard-section">
      <h2>{title}</h2>

      {cards.length === 0 ? (
        <p className="empty-state">No cards available.</p>
      ) : (
        <div className="card-list">
          {cards.map((card) => (
            <Link
              to={`/cards/${card.card_id}`}
              className="card-row"
              key={card.card_id}
            >
              <img
                src={card.image_url || "/placeholder-card.png"}
                alt={card.name}
                className="card-thumbnail"
              />

              <div className="card-info">
                <strong>{card.name}</strong>
                <span>{card.set_name}</span>
              </div>

              <div className="card-prices">
                <strong>{formatPrice(card.current_price)}</strong>

                <span
                  className={
                    card.change_pct > 0
                      ? "positive-change"
                      : card.change_pct < 0
                      ? "negative-change"
                      : "neutral-change"
                  }
                >
                  {formatChange(card.change_pct)}
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </section>
  );
}

export default CardList;