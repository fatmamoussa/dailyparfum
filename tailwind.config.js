module.exports = {
  content: ["./templates/**/*.html", "./**/templates/**/*.html"],
  theme: {
    extend: {
      colors: {
        ink: '#1c1511', cream: '#faf5ef',
        earth: { 50:'#faf5ef',100:'#f3e8db',200:'#eadfd3',300:'#d8c3ab',400:'#b9a899',500:'#8a3b1e',600:'#7a3418',700:'#5e2712',800:'#421b0c',900:'#2a1107' },
        gold: { 400:'#f0b060', 500:'#c77a2e', 600:'#b8651f' },
      
        pastel: { 500: '#86efac', 600: '#4ade80' }, 
        },
      fontFamily: {
        serif: ['"Cormorant Garamond"','Georgia','serif'],
        sans: ['Jost','system-ui','sans-serif'],
      },
      backgroundImage: {
        'gold-grad': 'linear-gradient(90deg,#8a3b1e 0%,#c77a2e 35%,#f0b060 55%,#b8651f 80%,#8a3b1e 100%)',
      },
    },
  },
  darkMode: 'media', // respecte prefers-color-scheme
}