export async function pay(send) {
  const reply = await send();
  return reply.ok ? { paid: true } : { paid: false };
}
