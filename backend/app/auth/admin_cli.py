import argparse
import asyncio

from app.auth.models import AccountRole
from app.auth.repository import AdvertiserRepository
from app.core.config import get_settings
from app.database.session import SessionFactory


async def change_role(email: str, role: AccountRole) -> bool:
    settings = get_settings()
    if settings.environment != "local":
        raise RuntimeError("La gestión local de roles solo está disponible en environment=local.")
    async with SessionFactory() as session:
        advertiser = await AdvertiserRepository(session).get_by_email(email)
        if advertiser is None:
            return False
        advertiser.role = role
        await session.commit()
        return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Promueve o degrada una cuenta existente en el entorno local."
    )
    parser.add_argument("action", choices=("promote", "demote"))
    parser.add_argument("email")
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Confirma la operación sin prompt; úsalo solo en automatización local controlada.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    role = AccountRole.ADMIN if args.action == "promote" else AccountRole.ADVERTISER
    if not args.yes:
        answer = input(
            f"¿Asignar rol {role.value} a {args.email.strip().lower()}? [s/N]: "
        )
        if answer.strip().lower() not in {"s", "si", "sí"}:
            print("Operación cancelada.")
            return 1
    changed = asyncio.run(change_role(args.email.strip().lower(), role))
    if not changed:
        print("La cuenta indicada no existe; no se realizaron cambios.")
        return 1
    print(f"Rol {role.value} asignado a {args.email.strip().lower()}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
