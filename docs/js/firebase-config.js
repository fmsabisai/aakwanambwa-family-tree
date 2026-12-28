// Public web config for the Aakwanambwa Firebase project (safe to publish; access is controlled by firestore.rules).
export const firebaseConfig = {
  apiKey: "AIzaSyDsH7AzMrM2B_nGV6LdEJlxvdWSRMHgYo8",
  authDomain: "aakwanambwa-family-tree.firebaseapp.com",
  projectId: "aakwanambwa-family-tree",
  storageBucket: "aakwanambwa-family-tree.firebasestorage.app",
  messagingSenderId: "680287558628",
  appId: "1:680287558628:web:58ef42645733f34a92c5f1"
};

// Photo gateway (Google Apps Script web app that keeps photos in a private Drive folder).
// Set after deploying apps-script/Code.gs (Deploy > New deployment > Web app).
export const PHOTO_API = "https://script.google.com/macros/s/AKfycbymgiiEjtBOivLN0B6B02QcsvCEuBOe2PLzfr2ehan8ej1R_ua12amRwzAaUOFyrf7X/exec";
