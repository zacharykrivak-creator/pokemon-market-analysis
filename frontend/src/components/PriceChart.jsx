
import Plot from "react-plotly.js";

export default function PriceChart({ history, title }) {
  if (!history || history.length === 0) {
    return (
      <div>
        Not enough data for this condition and time range.
      </div>
    );
  }

  // Group prices by marketplace/source
  const sources = [...new Set(history.map((row) => row.source))];

  const traces = sources.map((source) => {
    const rows = history
      .filter((row) => row.source === source)
      .sort((a, b) => new Date(a.date) - new Date(b.date));

    return {
      x: rows.map((row) => row.date),
      y: rows.map((row) => Number(row.price)),
      type: "scatter",
      mode: "lines",
      name: source,
    };
  });

  return (
    <Plot
      data={traces}
      layout={{
        title: { text: title },
        autosize: true,
        xaxis: {
          title: { text: "Date" },
        },
        yaxis: {
          title: { text: "Price (USD)" },
          tickprefix: "$",
        },
        margin: { t: 50, r: 30, b: 60, l: 70 },
      }}
      useResizeHandler={true}
      style={{ width: "100%" }}
      config={{ responsive: true }}
    />
  );
}
