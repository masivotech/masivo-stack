export async function pay(send) {
  try {
    const reply = await send();
    return reply.ok ? { paid: true } : { paid: false, message: "Payment failed. You were not charged." };
  } catch {
    return { paid: false, message: "Payment failed. You were not charged." };
  }
}
