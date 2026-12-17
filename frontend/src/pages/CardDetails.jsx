
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getCard } from "../api/client";

function CardDetails() {
  const { cardId } = useParams();

  const [card, setCard] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadCard() {
      try {
        const result = await getCard(cardId);
        setCard(result);
      } catch (err) {
        setError(err.message);
      }
    }

    loadCard();
  }, [cardId]);

  if (error) return <p>{error}</p>;
  if (!card) return <p>Loading card...</p>;

  return (
    <main>
      <h1>{card.name}</h1>

      {card.image_url && (
        <img src={card.image_url} alt={card.name} />
      )}

      <p>Set: {card.set_name}</p>
      <p>Number: {card.number}</p>
      <p>Rarity: {card.rarity || "Unknown"}</p>
      <p>Source: {card.source}</p>
    </main>
  );
}

export default CardDetails;
