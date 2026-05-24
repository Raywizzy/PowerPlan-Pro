"""Backup power sizing and cost comparison calculations."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LoadItem:
    name: str
    quantity: int
    watts: float
    hours_needed: float
    priority: str


@dataclass(frozen=True)
class PowerPlanInput:
    loads: tuple[LoadItem, ...]
    battery_capacity_wh: float
    inverter_rating_w: float
    depth_of_discharge_percent: float
    outage_duration_h: float
    solar_input_w: float
    generator_liters_per_hour: float
    fuel_cost_per_liter: float
    grid_cost_per_kwh: float


@dataclass(frozen=True)
class PowerPlanResult:
    total_connected_w: float
    essential_connected_w: float
    required_energy_wh: float
    usable_battery_wh: float
    solar_offset_wh: float
    estimated_runtime_h: float
    inverter_headroom_w: float
    generator_cost: float
    grid_recharge_cost: float
    recommendation: str
    shed_loads: tuple[str, ...]


def validate_plan(plan: PowerPlanInput) -> None:
    if not plan.loads:
        raise ValueError("loads must include at least one load item")
    positive_fields = {
        "battery_capacity_wh": plan.battery_capacity_wh,
        "inverter_rating_w": plan.inverter_rating_w,
        "depth_of_discharge_percent": plan.depth_of_discharge_percent,
        "outage_duration_h": plan.outage_duration_h,
        "generator_liters_per_hour": plan.generator_liters_per_hour,
        "fuel_cost_per_liter": plan.fuel_cost_per_liter,
        "grid_cost_per_kwh": plan.grid_cost_per_kwh,
    }
    for name, value in positive_fields.items():
        if value <= 0:
            raise ValueError(f"{name} must be greater than zero")
    if plan.depth_of_discharge_percent > 100:
        raise ValueError("depth_of_discharge_percent must be 100 or lower")
    if plan.solar_input_w < 0:
        raise ValueError("solar_input_w cannot be negative")
    for load in plan.loads:
        if load.quantity <= 0 or load.watts <= 0 or load.hours_needed < 0:
            raise ValueError(f"invalid load values for {load.name}")
        if load.priority not in {"essential", "important", "optional"}:
            raise ValueError(f"invalid priority for {load.name}")


def calculate_power_plan(plan: PowerPlanInput) -> PowerPlanResult:
    validate_plan(plan)
    total_connected_w = sum(load.quantity * load.watts for load in plan.loads)
    essential_connected_w = sum(
        load.quantity * load.watts for load in plan.loads if load.priority == "essential"
    )
    required_energy_wh = sum(
        load.quantity * load.watts * min(load.hours_needed, plan.outage_duration_h)
        for load in plan.loads
    )
    usable_battery_wh = plan.battery_capacity_wh * plan.depth_of_discharge_percent / 100
    solar_offset_wh = min(plan.solar_input_w * plan.outage_duration_h, required_energy_wh)
    net_energy_wh = max(0, required_energy_wh - solar_offset_wh)
    runtime_load_w = max(1, essential_connected_w)
    estimated_runtime_h = (usable_battery_wh + solar_offset_wh) / runtime_load_w
    inverter_headroom_w = plan.inverter_rating_w - total_connected_w
    generator_cost = plan.generator_liters_per_hour * plan.outage_duration_h * plan.fuel_cost_per_liter
    grid_recharge_cost = (usable_battery_wh / 1000) * plan.grid_cost_per_kwh

    shed_loads = tuple(load.name for load in plan.loads if load.priority == "optional")
    if inverter_headroom_w < 0:
        recommendation = "Reduce connected load before switching to inverter."
    elif estimated_runtime_h >= plan.outage_duration_h and net_energy_wh <= usable_battery_wh:
        recommendation = "Battery plan can cover the outage with current priorities."
    elif shed_loads:
        recommendation = "Shed optional loads and keep essential circuits online."
    else:
        recommendation = "Increase battery capacity or add generation support."

    return PowerPlanResult(
        total_connected_w=total_connected_w,
        essential_connected_w=essential_connected_w,
        required_energy_wh=required_energy_wh,
        usable_battery_wh=usable_battery_wh,
        solar_offset_wh=solar_offset_wh,
        estimated_runtime_h=estimated_runtime_h,
        inverter_headroom_w=inverter_headroom_w,
        generator_cost=generator_cost,
        grid_recharge_cost=grid_recharge_cost,
        recommendation=recommendation,
        shed_loads=shed_loads,
    )


def sample_plan() -> PowerPlanInput:
    return PowerPlanInput(
        loads=(
            LoadItem("Fridge", 1, 150, 8, "essential"),
            LoadItem("Router", 1, 18, 8, "essential"),
            LoadItem("Laptop", 2, 65, 6, "important"),
            LoadItem("LED lights", 6, 9, 6, "essential"),
            LoadItem("TV", 1, 110, 3, "optional"),
            LoadItem("POS terminal", 1, 35, 8, "essential"),
        ),
        battery_capacity_wh=2400,
        inverter_rating_w=1500,
        depth_of_discharge_percent=85,
        outage_duration_h=6,
        solar_input_w=250,
        generator_liters_per_hour=0.75,
        fuel_cost_per_liter=1.25,
        grid_cost_per_kwh=0.32,
    )


def result_as_dict(result: PowerPlanResult) -> dict[str, float | str]:
    return {
        "total_connected_w": round(result.total_connected_w, 2),
        "essential_connected_w": round(result.essential_connected_w, 2),
        "required_energy_wh": round(result.required_energy_wh, 2),
        "usable_battery_wh": round(result.usable_battery_wh, 2),
        "solar_offset_wh": round(result.solar_offset_wh, 2),
        "estimated_runtime_h": round(result.estimated_runtime_h, 2),
        "inverter_headroom_w": round(result.inverter_headroom_w, 2),
        "generator_cost": round(result.generator_cost, 2),
        "grid_recharge_cost": round(result.grid_recharge_cost, 2),
        "recommendation": result.recommendation,
        "shed_loads": ", ".join(result.shed_loads),
    }
