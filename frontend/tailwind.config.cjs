/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                crowdflow: {
                    green: '#10B981',
                    yellow: '#F59E0B',
                    red: '#EF4444',
                    blue: '#3B82F6',
                }
            }
        },
    },
    plugins: [],
}
