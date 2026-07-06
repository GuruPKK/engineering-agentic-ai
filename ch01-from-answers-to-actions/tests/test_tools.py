from trip_agent.tools import check_calendar, search_flights


def test_check_calendar_returns_chicago_meeting():
    result = check_calendar("next Tuesday")
    assert "Chicago" in result.summary
    assert result.events


def test_check_calendar_unknown_date_is_empty():
    result = check_calendar("next Friday")
    assert result.events == ()
    assert "No events" in result.summary


def test_search_flights_chicago_has_options_under_budget():
    result = search_flights("Chicago", "2:00 PM")
    assert result.options
    assert all(option.price_usd < 1500 for option in result.options)
    assert "Chicago" in result.summary


def test_search_flights_unknown_destination_is_empty():
    result = search_flights("Seattle", "2:00 PM")
    assert result.options == ()
    assert "No flights" in result.summary
