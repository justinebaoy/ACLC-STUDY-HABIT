(function () {
  var dataElement = document.getElementById("chart-data");
  if (!dataElement) return;

  var specs;
  try {
    specs = JSON.parse(dataElement.textContent);
  } catch (error) {
    return;
  }

  if (!Array.isArray(specs) || specs.length === 0) return;
  if (typeof window.Chart !== "function") return;

  var reduceMotion = window.matchMedia
    ? window.matchMedia("(prefers-reduced-motion: reduce)").matches
    : false;

  specs.forEach(function (spec) {
    var canvas = document.querySelector('canvas[data-chart="' + spec.id + '"]');
    if (!canvas) return;

    var context = canvas.getContext("2d");
    if (!context) return;

    var borderColors = spec.colors.map(function (color) {
      return String(color).toUpperCase() === "#D69A50" ? "#9A6E39" : color;
    });

    new window.Chart(context, {
      type: "bar",
      data: {
        labels: spec.labels,
        datasets: [
          {
            label: spec.title,
            data: spec.values,
            backgroundColor: spec.colors,
            borderColor: borderColors,
            borderWidth: 1,
            borderRadius: 4,
            maxBarThickness: 64
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: reduceMotion ? false : { duration: 200 },
        interaction: {
          mode: "nearest",
          intersect: true
        },
        plugins: {
          legend: {
            display: false
          },
          tooltip: {
            bodyFont: {
              size: 14
            },
            filter: function (item) {
              return item.raw !== null && item.raw !== undefined;
            },
            callbacks: {
              label: function (item) {
                var value = item.raw;
                if (value === null || value === undefined) return "";
                if (spec.format === "percent") {
                  return Number(value).toFixed(1) + "% of valid responses";
                }
                return Math.round(value) + (Math.round(value) === 1 ? " response" : " responses");
              }
            }
          }
        },
        scales: {
          x: {
            grid: {
              display: false
            },
            ticks: {
              color: "#56667A",
              maxRotation: 40,
              minRotation: 0,
              autoSkip: false,
              font: {
                size: 16
              }
            }
          },
          y: {
            beginAtZero: true,
            max: spec.y_max === null ? undefined : spec.y_max,
            ticks: {
              color: "#56667A",
              precision: 0,
              stepSize: spec.format === "percent" ? 20 : undefined,
              font: {
                size: 14
              },
              callback: function (value) {
                return spec.format === "percent" ? value + "%" : value;
              }
            },
            grid: {
              color: "#DCE5E2"
            },
            title: {
              display: true,
              text: spec.y_title,
              color: "#56667A",
              font: {
                size: 14
              }
            }
          }
        }
      }
    });
  });
})();
