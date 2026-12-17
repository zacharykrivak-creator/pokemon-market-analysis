
const API_URL = import.meta.env.VITE_API_URL;

// Search for cards by name
export async function searchCards(name) {
  const response = await fetch(
    `${API_URL}/cards?name=${encodeURIComponent(name)}`
  );

  if (!response.ok) {
    throw new Error("Unable to search for cards.");
  }

  return response.json();
}

// Retrieve an individual card
export async function getCard(cardId) {
  const response = await fetch(`${API_URL}/cards/${cardId}`);

  if (!response.ok) {
    throw new Error("Unable to retrieve card details.");
  }

  return response.json();
}
