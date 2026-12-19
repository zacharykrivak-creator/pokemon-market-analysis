
import { Link } from "react-router-dom";
import { CONDITIONS, RANGES } from "../constants";

function CardDisplay({ card }) {
  return (
    <div className="card-display">
      <Link to={`/cards/${card.id}`}>
        {card.image_url && (
          <img src={card.image_url} alt={card.name} />
        )}

        <h3>{card.name}</h3>
        <p>{card.set_name}</p>
        <p>Card Number: {card.number}</p>
        <p>Rarity: {card.rarity || "Unknown"}</p>
      </Link>
    </div>
  );
}

export default CardDisplay;
