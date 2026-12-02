import { useEffect, useState } from "react";

function rollNumber() {
  return 2 + Math.floor(Math.random() * 8);
}

export function useArithmeticChallenge() {
  const [challenge, setChallenge] = useState<{ a: number; b: number } | null>(null);

  useEffect(() => {
    // The server and the first client render use the same initial markup.
    setChallenge({ a: rollNumber(), b: rollNumber() });
  }, []);

  return challenge;
}
