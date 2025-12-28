
Boreholes {
	T integer
	BoreholeID character pk
	BlockID character pk
	BlockName character
	Name character
	Name1 character
	RowID character
	PairedType integer
	PairedNumber integer
	Length numeric
	InitiatialLength numeric
	Diameter numeric
	Space numeric
	Overboring numeric
	Angle numeric
	Azimuth numeric
	X numeric
	Y numeric
	Z numeric
	CrushEnergy numeric
	DrillingEnergy numeric
	UseDrillingEnergy integer
	BlastedZone numeric
	BottomResistance numeric
	RockID character
	Totalblasttime numeric
	WaterLevel numeric
	ResistanceDist numeric
	ResistanceX numeric
	BlastTime numeric
	ResistanceY numeric
	ChargeTemplateID character
	GPSAccuracy integer
	ElectronicDelayRouteIndex integer
	HolePrintAngleNote integer
	Source integer
	KobusID character
	HoleSpacing numeric
	SpecificConsumption numeric
	RowSpacing numeric
	HoleChargeType integer
	HoleMarkerFlag integer
	HoleMarkerFlagName integer
	HoleKind integer
}

Boreholes3D {
	HoleID character pk
	T integer
	Name character
	RowID character
	Length numeric
	Diameter numeric
	Angle numeric
	Azimuth numeric
	X numeric
	Y numeric
	Z numeric
	CrushEnergy numeric
	BlockID integer > BlockInfo.BlockID
}

BlockInfo {
	BlockID character pk
	BlockName character
	CrushEnergy numeric
	HolesSpace integer
	RowsDistance integer
	HoriZonName character
	TopLevel double
	HolesNumber integer
	TotalHolesLength double
	RockID character
	RockName character
	RockRigity double
	RockDensity double
}

ReliefPoints {
	ID serial pk
	X numeric
	Y numeric
	Z numeric
	PointOrder integer
	ReliefItemID integer > ReliefItems.ItemID
}

DrillingBlocks {
	block_name character
	pit_name character
	date_time_updated character
	is_blasted boolean
	id character pk
}

DrillingRigs {
	id character pk
	name character
	work_name character
	pribor_type character
	model character
	is_active boolean
	date_time_created character
	equipment_kind_id character
	inventory_number character
}

PlannedHoles {
	block_id character pk
	hole_number character pk
	x numeric
	y numeric
	z numeric
	depth_project numeric
}

ActualHoles {
	row_id serial pk
	id character
	hole_number character
	block_id character
	pribor_id character
	operator_id character
	bit_id character
	rock_id character
	x numeric
	y numeric
	z numeric
	depth numeric
	depth_project numeric
	drill_seconds numeric
	clean_seconds numeric
	date_time_begin character
	date_time_end character
	shift_id character
	ver integer
	is_deleted boolean
	timeinsert character
}

ReliefItems {
	BlockID character
	ItemID character pk
	TID character
	Z_Level numeric
}

