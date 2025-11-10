document
  .getElementById("predictionForm")
  .addEventListener("submit", async (e) => {
    e.preventDefault();

    const formData = {
      longitude: parseFloat(document.getElementById("longitude").value),
      latitude: parseFloat(document.getElementById("latitude").value),
      housing_median_age: parseFloat(
        document.getElementById("housing_median_age").value
      ),
      total_rooms: parseFloat(document.getElementById("total_rooms").value),
      total_bedrooms: parseFloat(
        document.getElementById("total_bedrooms").value
      ),
      population: parseFloat(document.getElementById("population").value),
      households: parseFloat(document.getElementById("households").value),
      median_income: parseFloat(document.getElementById("median_income").value),
      ocean_proximity: document.getElementById("ocean_proximity").value,
    };

    try {
      const response = await fetch("/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(formData),
      });

      const result = await response.json();

      if (result.status === "success") {
        document.getElementById("result").classList.remove("hidden");
        document.getElementById(
          "prediction"
        ).textContent = `$${result.predicted_price.toLocaleString()}`;
      } else {
        alert("Error: " + result.message);
      }
    } catch (error) {
      alert("Error making prediction: " + error.message);
    }
  });
