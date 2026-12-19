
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


// Retrieve historical card prices
export async function getPriceHistory(
  cardId,
  { condition, gradingCompany, grade, source, days } = {}
) {
  const params = new URLSearchParams();

  if (condition) params.append("condition", condition);
  if (gradingCompany) params.append("grading_company", gradingCompany);
  if (grade !== null && grade !== undefined) {
    params.append("grade", grade);
  }
  if (source) params.append("source", source);
  if (days !== null && days !== undefined) {
    params.append("days", days);
  }

  const response = await fetch(
    `${API_URL}/cards/${encodeURIComponent(cardId)}/prices/history?${params.toString()}`
  );

  if (!response.ok) {
    throw new Error("Unable to retrieve card price history.");
  }

  return response.json();
}

// Retrieve summarized card pricing
export async function getPriceSummary(
  cardId,
  { days, condition, gradingCompany, grade } = {}
) {
  const params = new URLSearchParams();

  if (days !== null && days !== undefined) {
    params.append("days", days);
  }
  if (condition) params.append("condition", condition);
  if (gradingCompany) params.append("grading_company", gradingCompany);
  if (grade !== null && grade !== undefined) {
    params.append("grade", grade);
  }

  const response = await fetch(
    `${API_URL}/cards/${encodeURIComponent(cardId)}/prices/summary?${params.toString()}`
  );

  if (!response.ok) {
    throw new Error("Unable to retrieve card price summary.");
  }

  return response.json();
}


export async function getDashboard({
  condition = "NM",
  days = 30,
  limit = 5,
} = {}) {
  const params = new URLSearchParams();

  if (condition) params.append("condition", condition);

  if (days !== null && days !== undefined) {
    params.append("days", days);
  }

  if (limit !== null && limit !== undefined) {
    params.append("limit", limit);
  }

  const response = await fetch(
    `${API_URL}/dashboard?${params.toString()}`
  );

  if (!response.ok) {
    throw new Error("Unable to retrieve dashboard data.");
  }

  return response.json();
}
