// PostCSS pēcapstrāde: Autoprefixer pievieno pārlūku prefiksus, cssnano minimizē CSS
module.exports = {
  plugins: [
    require("autoprefixer"),
    require("cssnano")(),
  ],
};
